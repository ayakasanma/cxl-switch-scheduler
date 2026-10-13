// switch_top.sv — Block: the one policy-selectable CXL scheduler switch top
// Spec: specs/CXL_SPEC.md v1.0 sections 3, 4, 5; docs/phase-3-uarch/common_framework.md item 5
// Coding style: lowRISC SV Style Guide + project overrides (i_/o_ prefix, clk, synchronous rst_n)
//
// Common framework, identical for every policy:
//   N_SRC cxl_desc_fifo instances (D16, 105-bit descriptors) -> one cxl_out_hold -> memory output.
//   Only the arrival-metadata option of the FIFOs (TS_EN) and the contents of the policy slot
//   depend on POLICY. There is no policy-dependent pipeline, bypass or buffering.
//
// Parameters (both overridable with Verilator -G, e.g. -GN_SRC=8 -GPOLICY=1):
//   N_SRC  : number of request sources, 4, 8 or 16.
//   POLICY : integer encoding of cxl_sched_pkg::policy_e
//            0 = POLICY_FCFS, 1 = POLICY_RR, 2 = POLICY_FAI_MAIN, 3 = POLICY_FAI_ALG2.
//
// Flattened ports: source h occupies bit h of i_in_valid/o_in_ready and bits
// [h*105 +: 105] of i_in_desc.
//
// MILESTONE M2 STATUS: common shell only. The per-source FIFOs and the shared hold controller are
// instantiated and connected; NO policy is implemented and the shared arrival counter is absent.
// Every POLICY value (0..3 and any unknown encoding) fails elaboration with an explicit $fatal in
// the policy slot below; there is no default, dummy or pass-through scheduler, so this top cannot
// be simulated or synthesized yet. Lint of this file is a parse/type-resolution check that ends
// in that intentional rejection; it is not functional verification. FCFS and RR are added by
// milestones M3/M4, the FAI interpretations only after the common-architecture review.
module switch_top #(
  parameter int unsigned N_SRC  = 4,
  parameter int unsigned POLICY = 0
) (
  input  logic                                     clk,
  input  logic                                     rst_n,
  // Per-source input handshake
  input  logic [N_SRC-1:0]                         i_in_valid,
  output logic [N_SRC-1:0]                         o_in_ready,
  input  logic [N_SRC*cxl_sched_pkg::L_DESC_W-1:0] i_in_desc,
  // Single memory-output handshake
  output logic                                     o_out_valid,
  input  logic                                     i_out_ready,
  output logic [cxl_sched_pkg::L_DESC_W-1:0]       o_out_desc,
  output logic [$clog2(N_SRC)-1:0]                 o_out_source
);

  import cxl_sched_pkg::*;

  // --- Local parameters ---
  localparam int unsigned L_SRC_W = $clog2(N_SRC);
  localparam int unsigned L_CNT_W = $bits(fifo_count_t);

  // Integer encodings of policy_e, comparable with the POLICY parameter
  localparam int unsigned L_POLICY_FCFS     = {{(32-L_POLICY_W){1'b0}}, POLICY_FCFS};
  localparam int unsigned L_POLICY_RR       = {{(32-L_POLICY_W){1'b0}}, POLICY_RR};
  localparam int unsigned L_POLICY_FAI_MAIN = {{(32-L_POLICY_W){1'b0}}, POLICY_FAI_MAIN};
  localparam int unsigned L_POLICY_FAI_ALG2 = {{(32-L_POLICY_W){1'b0}}, POLICY_FAI_ALG2};

  // Arrival metadata exists only for FCFS and both FAI interpretations; RR has structurally none.
  localparam bit L_TS_EN = (POLICY == L_POLICY_FCFS) || (POLICY == L_POLICY_FAI_MAIN) ||
                           (POLICY == L_POLICY_FAI_ALG2);

  // Width of the opaque grant context carried through cxl_out_hold. FCFS and RR need no context
  // and leave it at the minimum width of 1 (driven 0). A later FAI milestone sets the width its
  // class/quota context needs here; the hold controller itself does not change.
  localparam int unsigned L_CTX_W = 1;

  // --- Signal declarations ---
  // FIFO status, beginning-of-cycle state (source h occupies the h-th slice)
  logic [N_SRC-1:0]          head_valid;
  logic [N_SRC*L_DESC_W-1:0] head_desc;
  logic [N_SRC*L_TS_W-1:0]   head_ts;     // all-zero when L_TS_EN=0
  logic [N_SRC*L_CNT_W-1:0]  fifo_count;
  logic [N_SRC-1:0]          push;        // input handshakes completing at this edge
  logic [N_SRC-1:0]          pop;         // one-hot or zero, from the hold controller

  // Arrival timestamp written with every push of this cycle (same value for all sources)
  ts_t                       arrival_ts;

  // Policy slot outputs: combinational candidate for this cycle
  logic                      cand_valid;
  logic [L_SRC_W-1:0]        cand_source;
  logic [L_CTX_W-1:0]        cand_ctx;

  // Policy slot inputs from the hold controller: grant actually offered this cycle
  logic [L_SRC_W-1:0]        grant_source;
  logic [L_CTX_W-1:0]        grant_ctx;
  logic                      grant_held;
  logic                      fire;

  // --- Continuous assignments ---
  assign push         = i_in_valid & o_in_ready;
  assign o_out_source = grant_source;

  // --- Elaboration-time parameter check ---
  generate
    if ((N_SRC != 4) && (N_SRC != 8) && (N_SRC != 16)) begin : gen_bad_n_src
      $fatal(1, "switch_top: N_SRC=%0d is not supported (4, 8 or 16)", N_SRC);
    end
  endgenerate

  // --- Common per-source descriptor FIFOs (identical for every policy except TS_EN) ---
  generate
    for (genvar h = 0; h < N_SRC; h++) begin : gen_fifo
      cxl_desc_fifo #(
        .DEPTH  (L_FIFO_DEPTH),
        .DESC_W (L_DESC_W),
        .TS_EN  (L_TS_EN),
        .TS_W   (L_TS_W)
      ) u_fifo (
        .clk          (clk),
        .rst_n        (rst_n),
        .i_in_valid   (i_in_valid[h]),
        .o_in_ready   (o_in_ready[h]),
        .i_in_desc    (i_in_desc[h*L_DESC_W +: L_DESC_W]),
        .i_in_ts      (arrival_ts),
        .i_pop        (pop[h]),
        .o_head_valid (head_valid[h]),
        .o_head_desc  (head_desc[h*L_DESC_W +: L_DESC_W]),
        .o_head_ts    (head_ts[h*L_TS_W +: L_TS_W]),
        .o_count      (fifo_count[h*L_CNT_W +: L_CNT_W])
      );
    end
  endgenerate

  // --- Common output hold/stall controller (identical for every policy) ---
  cxl_out_hold #(
    .N_SRC  (N_SRC),
    .DESC_W (L_DESC_W),
    .CTX_W  (L_CTX_W)
  ) u_out_hold (
    .clk           (clk),
    .rst_n         (rst_n),
    .i_cand_valid  (cand_valid),
    .i_cand_source (cand_source),
    .i_cand_ctx    (cand_ctx),
    .i_head_valid  (head_valid),
    .i_head_desc   (head_desc),
    .o_out_valid   (o_out_valid),
    .i_out_ready   (i_out_ready),
    .o_out_desc    (o_out_desc),
    .o_out_source  (grant_source),
    .o_grant_ctx   (grant_ctx),
    .o_grant_held  (grant_held),
    .o_fire        (fire),
    .o_pop         (pop)
  );

  // ===========================================================================================
  // POLICY SLOT BEGIN — the only policy-dependent logic in the switch
  //
  // Uniform internal policy interface (all signals are declared above):
  //   inputs  : clk, rst_n
  //             head_valid [N_SRC]          head present, beginning-of-cycle
  //             fifo_count [N_SRC*L_CNT_W]  occupancy 0..D, beginning-of-cycle
  //             head_ts    [N_SRC*L_TS_W]   head arrival timestamps (meaningful only if L_TS_EN)
  //             push       [N_SRC]          input handshake completing at this edge
  //             fire                        output transfer completing at this edge
  //             grant_source [L_SRC_W]      source offered this cycle (the one that fires/pops)
  //             grant_ctx  [L_CTX_W]        context offered this cycle
  //             grant_held                  1: the offered grant is a latched, stalled grant
  //   outputs : cand_valid, cand_source [L_SRC_W], cand_ctx [L_CTX_W]
  //             arrival_ts [L_TS_W]         part A, only when L_TS_EN
  //
  // Rules for a policy implementation:
  //   - cand_* are combinational functions of beginning-of-cycle state only; they must not depend
  //     on i_out_ready, fire or pop of the same cycle. A candidate must name a source whose
  //     head_valid is 1 whenever any eligible head exists (no control-only bubbles).
  //   - Only fire=1 consumes quota, increments service counts (B/S) and dequeues. Such
  //     fire-driven accounting is charged to grant_source/grant_ctx, never to the policy's own
  //     candidate: while grant_held=1 the candidate is ignored by the hold controller and may
  //     differ from the held grant.
  //   - Approved state updates that are not caused by fire remain allowed: synchronous reset
  //     (spec 5), the FAI window index advancing on every non-reset cycle and the closing-edge
  //     classification with B/S clear (spec 8.1, 8.4), empty-turn / empty-class visit advance and
  //     quota renewal without service consumption (spec 7 Q2, 8.3 Q2), and the free-running
  //     arrival counter (spec 6). None of them may alter a held grant (spec 4 stall
  //     clarification); they take effect for unlocked selections only.
  //   - Post-edge occupancy of source h is fifo_count[h] + push[h] - (fire && grant_source==h).
  // ===========================================================================================

  // --- Policy slot part A: shared arrival metadata (FCFS / FAI only) ---
  generate
    if (L_TS_EN) begin : gen_arrival_ts
      // The shared free-running cycle counter that drives arrival_ts belongs to milestone M3.
      // It is intentionally absent: arrival_ts has no driver until it is added here.
    end else begin : gen_no_arrival_ts
      // No arrival counter and no timestamp storage. The FIFOs ignore i_in_ts when TS_EN=0.
      assign arrival_ts = '0;
    end
  endgenerate

  // --- Policy slot part B: scheduler (exactly one branch elaborates) ---
  generate
    case (POLICY)
      L_POLICY_FCFS: begin : gen_policy_fcfs
        $fatal(1, "switch_top: policy POLICY_FCFS (POLICY=%0d) is not implemented", POLICY);
      end
      L_POLICY_RR: begin : gen_policy_rr
        $fatal(1, "switch_top: policy POLICY_RR (POLICY=%0d) is not implemented", POLICY);
      end
      L_POLICY_FAI_MAIN: begin : gen_policy_fai_main
        $fatal(1, "switch_top: policy POLICY_FAI_MAIN (POLICY=%0d) is not implemented", POLICY);
      end
      L_POLICY_FAI_ALG2: begin : gen_policy_fai_alg2
        $fatal(1, "switch_top: policy POLICY_FAI_ALG2 (POLICY=%0d) is not implemented", POLICY);
      end
      default: begin : gen_policy_unknown
        $fatal(1, "switch_top: POLICY=%0d is not a cxl_sched_pkg::policy_e encoding", POLICY);
      end
    endcase
  endgenerate

  // ===========================================================================================
  // POLICY SLOT END
  // ===========================================================================================

endmodule
