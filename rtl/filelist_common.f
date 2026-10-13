// RTL Source Filelist — common framework blocks (descriptor package + per-source FIFO)
// Usage: -f rtl/filelist_common.f (verilator/vcs/xrun/questa) or parsed by run_sim.sh (iverilog)
// Convention: packages first, then modules in dependency order
// Paths are relative to the repository root.

// --- Packages ---
rtl/include/cxl_sched_pkg.sv

// --- Common modules ---
rtl/common/cxl_desc_fifo.sv
