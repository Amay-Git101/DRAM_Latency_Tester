import m5
from m5.objects import *
from m5.util import addToPath
import optparse

# --- 1. Define Command-Line Options ---
# This allows us to change timings without editing the file
parser = optparse.OptionParser()

# Add options for the three key DRAM latency parameters
parser.add_option('--tcl', type="int", default=11, help="DRAM tCL (CAS Latency) in cycles")
parser.add_option('--trcd', type="int", default=11, help="DRAM tRCD (Row to Column Delay) in cycles")
parser.add_option('--trp', type="int", default=11, help="DRAM tRP (Row Precharge) in cycles")

(options, args) = parser.parse_args()

print(f"--- Using DRAM Timings: tCL={options.tcl}, tRCD={options.trcd}, tRP={options.trp} ---")

# --- 2. Create the System Object ---
system = System()

# --- 3. Setup Clock and Memory ---
system.clk_domain = SrcClockDomain()
system.clk_domain.clock = '1GHz'
system.clk_domain.voltage_domain = VoltageDomain()

system.mem_mode = 'timing'  # Use 'timing' mode for performance analysis
system.mem_ranges = [AddrRange('512MB')]

# --- 4. Configure the Memory Controller ---
# This is the core of our experiment
# Create a memory bus
system.membus = SystemXBar()

# Create memory controller with DDR3_1600_8x8 DRAM interface
system.mem_ctrl = MemCtrl()
system.mem_ctrl.dram = DDR3_1600_8x8()
system.mem_ctrl.dram.range = system.mem_ranges[0]

# **Apply the timings from our command-line options**
# gem5 timing parameters need to be strings with time units
# We convert cycles to nanoseconds based on DDR3-1600 (1.25ns cycle time)
system.mem_ctrl.dram.tCL = f"{options.tcl * 1.25}ns"
system.mem_ctrl.dram.tRCD = f"{options.trcd * 1.25}ns"
system.mem_ctrl.dram.tRP = f"{options.trp * 1.25}ns"

# Connect memory controller to the memory bus
system.mem_ctrl.port = system.membus.mem_side_ports

# --- 5. Configure the CPU ---
system.cpu = X86TimingSimpleCPU()

# --- 6. Connect CPU to Memory Bus ---
system.cpu.icache_port = system.membus.cpu_side_ports
system.cpu.dcache_port = system.membus.cpu_side_ports

# --- 7. Setup System-Wide Components ---
# Create the interrupt controller (required for X86)
system.cpu.createInterruptController()

# For X86, connect interrupts to memory
system.cpu.interrupts[0].pio = system.membus.mem_side_ports
system.cpu.interrupts[0].int_requestor = system.membus.cpu_side_ports
system.cpu.interrupts[0].int_responder = system.membus.mem_side_ports

# Connect system port to the memory bus
system.system_port = system.membus.cpu_side_ports

# --- 8. Define the Workload ---
# Use the known-good 'hello' program
hello_path = 'tests/test-progs/hello/bin/x86/linux/hello'
system.workload = SEWorkload.init_compatible(hello_path)

# Create the process and set its command
process = Process()
process.cmd = [hello_path]
system.cpu.workload = process
system.cpu.createThreads()

# --- 9. Instantiate and Run the Simulation ---
root = Root(full_system=False, system=system)
m5.instantiate()

print("Beginning gem5 simulation...")
exit_event = m5.simulate()

print(f"Exiting @ tick {m5.curTick()} because {exit_event.getCause()}")
