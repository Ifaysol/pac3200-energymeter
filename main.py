import time
from rich.table import Table
from rich.console import Console
from DataRead import read_measurements

console = Console()

if __name__ == "__main__":
    while True:
        measurements = read_measurements()

        table = Table(title="⚡ Siemens PAC3200 Real-time Measurements")

        table.add_column("Parameter", style="cyan", no_wrap=True)
        table.add_column("Value", justify="right", style="magenta")
        table.add_column("Unit", justify="center", style="green")

        unit_map = {
            "Voltage": "V",
            "Current": "A",
            "Power": "W",
            "Apparent": "VA",
            "Reactive": "var",
            "Frequency": "Hz",
            "Power_Factor": "",       # dimensionless
            "Energy": "kWh"
        }

        for param, value in measurements.items():
            # Auto-detect unit
            unit = ""
            for key, u in unit_map.items():
                if key.lower() in param.lower():
                    unit = u
                    break

            if value is None:
                display_val = "❌ error"
            else:
                # Energy values integer-like, অন্যগুলো float
                if "Energy" in param:
                    display_val = f"{value:.0f}"   # no decimal for kWh
                elif "Factor" in param:
                    display_val = f"{value:.3f}"   # PF usually 0.95 etc.
                else:
                    display_val = f"{value:.2f}"

            table.add_row(param, display_val, unit)

        console.clear()
        console.print(table)
        time.sleep(2)
