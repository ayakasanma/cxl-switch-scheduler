// Pin replay of existing mapped netlists; no RTL oracle or library model is bundled.
`timescale 1ns/1ps
`ifndef POWER_N_SRC
`define POWER_N_SRC 4
`endif
module tb;
  localparam integer N = `POWER_N_SRC;
  logic clk = 0, rst_n = 0;
  logic [N-1:0] i_in_valid = 0;
  logic [N*105-1:0] i_in_desc = 0;
  logic i_out_ready = 0;
  wire [N-1:0] o_in_ready;
  wire o_out_valid;
  wire [104:0] o_out_desc;
  wire [$clog2(N)-1:0] o_out_source;
  switch_top dut (.*);
  always #12.5 clk = ~clk;

  integer fd, result_fd, rc, magic, vector_n, cycles, seed, policy, period_ps, resets;
  integer index, row_index, accepted = 0, fires = 0;
  integer per_source_accept [N], per_source_fire [N];
  logic [N-1:0] expected_ready;
  logic expected_valid;
  logic [$clog2(N)-1:0] expected_source;
  logic [104:0] expected_desc;
  string vector_path, result_path, saif_path;
  realtime start_time;

  initial begin
    if (!(N == 4 || N == 8 || N == 16)) $fatal(1, "unsupported N");
    if (!$value$plusargs("vectors=%s", vector_path) ||
        !$value$plusargs("result=%s", result_path) ||
        !$value$plusargs("saif=%s", saif_path)) $fatal(1, "vectors/result/saif plusargs required");
    fd = $fopen(vector_path, "r");
    if (fd == 0) $fatal(1, "cannot open vectors");
    rc = $fscanf(fd, "%h %d %d %d %d %d %d\n", magic, vector_n, cycles, seed, policy, period_ps, resets);
    if (rc != 7 || magic != 'h43585031 || vector_n != N || cycles != 100000 ||
        seed != 509 || policy < 0 || policy > 2 || period_ps != 25000 || resets != 3)
      $fatal(1, "invalid primary power header");
    for (integer h = 0; h < N; h++) begin
      per_source_accept[h] = 0;
      per_source_fire[h] = 0;
    end
    repeat (3) @(negedge clk); // Three synchronous reset edges, outside activity.
    if (o_in_ready !== {N{1'b0}} || o_out_valid !== 1'b0)
      $fatal(1, "handshake active/unknown during synchronous reset");
`ifndef POWER_NO_SAIF
    $set_toggle_region(tb.dut);
    $toggle_start();
`endif
    start_time = $realtime;
    rst_n = 1;
    for (index = 0; index < cycles; index++) begin
      rc = $fscanf(fd, "%d %h %h %h %h %h %h %h\n", row_index, i_in_valid,
                    i_in_desc, i_out_ready, expected_ready, expected_valid, expected_source, expected_desc);
      if (rc != 8 || row_index != index) $fatal(1, "bad/missing vector row %0d", index);
      #12; // Check stable combinational pins before the closing rising edge.
      if (o_in_ready !== expected_ready || o_out_valid !== expected_valid)
        $fatal(1, "cycle %0d ready/valid mismatch actual=%h/%b expected=%h/%b",
               index, o_in_ready, o_out_valid, expected_ready, expected_valid);
      if (expected_valid && (o_out_source !== expected_source || o_out_desc !== expected_desc))
        $fatal(1, "cycle %0d valid source/full105 mismatch", index);
      for (integer h = 0; h < N; h++) begin
        if (i_in_valid[h] && o_in_ready[h]) begin
          accepted++;
          per_source_accept[h]++;
        end
      end
      if (o_out_valid && i_out_ready) begin
        fires++;
        per_source_fire[o_out_source]++;
      end
      @(negedge clk);
    end
`ifndef POWER_NO_SAIF
    $toggle_stop();
    $toggle_report(saif_path, 1.0e-9, tb.dut);
`endif
    if ($realtime - start_time != 2500000.0) $fatal(1, "wrong activity duration");
    rc = $fscanf(fd, "%s", vector_path);
    if (rc == 1) $fatal(1, "extra vector rows/content");
    $fclose(fd);
    result_fd = $fopen(result_path, "w");
    if (result_fd == 0) $fatal(1, "cannot open result file");
    $fdisplay(result_fd, "GATE_REPLAY_COMPLETE cycles=%0d n=%0d policy=%0d seed=%0d duration_ns=2500000 accepted=%0d fires=%0d",
              cycles, N, policy, seed, accepted, fires);
    for (integer h = 0; h < N; h++)
      $fdisplay(result_fd, "source=%0d accepted=%0d fires=%0d outstanding=%0d", h,
                per_source_accept[h], per_source_fire[h], per_source_accept[h] - per_source_fire[h]);
    $fclose(result_fd);
    $display("GATE_REPLAY_COMPLETE cycles=%0d accepted=%0d fires=%0d ZERO_DELAY_NO_SDF", cycles, accepted, fires);
    $finish;
  end
endmodule
