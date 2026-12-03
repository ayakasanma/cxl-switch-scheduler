// RTL Source Filelist — complete policy-selectable switch (package + common blocks + Stage 2
// CGOF scheduler + switch_top)
// Usage: -f rtl/filelist_switch.f (verilator/vcs/xrun/questa) or parsed by run_sim.sh (iverilog)
// Convention: packages first, then modules in dependency order
// Paths are relative to the repository root.

// --- Packages ---
rtl/include/cxl_sched_pkg.sv

// --- Common modules ---
rtl/common/cxl_desc_fifo.sv
rtl/common/cxl_out_hold.sv
rtl/common/cxl_fcfs_sel.sv
rtl/common/cxl_fai_main_sched.sv
rtl/common/cxl_rr_sched.sv

// --- Stage 2 CGOF scheduler (switch_top POLICY=4) ---
rtl/experimental/cxl_cgof_sched.sv

// --- Top ---
rtl/top/switch_top.sv
