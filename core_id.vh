// --------------------------------------------------------------------------
//
// core_id.vh - which copy of the core this is: Test or Production
//
// With the project's own file names (Arcade-Midway-Wolf-Unit_test.qpf in
// Test, Arcade-Midway-Wolf-Unit.qpf in Production), the only file that differs
// between the Test and the Production copy of the core; tools/promote.py never
// copies it to Production. Changing it changes no logic.
//
//   CORE_NAME  the core's name in the CONF_STR (after "A."). MiSTer names the
//              core's config file after it.
//
// Production:  "MIDWAYW"
// Test:        "MIDWAYWT"
//
// --------------------------------------------------------------------------

`define CORE_NAME   "MIDWAYW"
