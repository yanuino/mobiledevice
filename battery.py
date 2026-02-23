import csv
import os
from datetime import datetime

from pymobiledevice3.lockdown import create_using_usbmux
from pymobiledevice3.services.diagnostics import DiagnosticsService

CSV_FILE = "iphone_battery.csv"


def main():
    try:
        # Connect to the device
        lockdown = create_using_usbmux(autopair=False)
        imei = lockdown.get_value(key="InternationalMobileEquipmentIdentity")
        print(f"IMEI: {imei}")
        raw_info = DiagnosticsService(lockdown=lockdown).get_battery()
        print("Battery Information:")

        # Prepare data row
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Extract battery properties
        design_capacity = raw_info.get("DesignCapacity", "")
        nominal_charge_capacity = raw_info.get("NominalChargeCapacity", "")
        health_pct = ""
        if "NominalChargeCapacity" in raw_info and "DesignCapacity" in raw_info:
            health_pct = f"{(raw_info['NominalChargeCapacity'] / raw_info['DesignCapacity']) * 100:.2f}"

        cycle_count = raw_info.get("CycleCount", "")
        current_capacity = raw_info.get("AppleRawCurrentCapacity", "")
        max_capacity = raw_info.get("AppleRawMaxCapacity", "")
        voltage = raw_info.get("Voltage", "")

        cell_voltage = ""
        min_pack_voltage = ""
        max_pack_voltage = ""
        battery_health_metric = ""
        chemical_weighted_ra = ""

        if "BatteryData" in raw_info:
            cell_voltage = raw_info['BatteryData'].get("CellVoltage", "")
            lifetime = raw_info['BatteryData'].get("LifetimeData", {})
            min_pack_voltage = lifetime.get("MinimumPackVoltage", "")
            max_pack_voltage = lifetime.get("MaximumPackVoltage", "")
            battery_health_metric = raw_info['BatteryData'].get("BatteryHealthMetric", "")
            chemical_weighted_ra = raw_info['BatteryData'].get("ChemicalWeightedRa", "")

        # Define CSV headers
        headers = [
            "Timestamp",
            "IMEI",
            "Design Capacity (mAh)",
            "Nominal Charge Capacity (mAh)",
            "Battery Health (calculated) (%)",
            "Cycle Count",
            "Current Capacity (mAh)",
            "Max Capacity (mAh)",
            "Voltage (mV)",
            "Cell Voltage (mV)",
            "Min Pack Voltage (mV)",
            "Max Pack Voltage (mV)",
            "Battery Health Metric",
            "Chemical Weighted Ra (mOhms)",
        ]

        # Data row
        data_row = [
            timestamp,
            imei,
            design_capacity,
            nominal_charge_capacity,
            health_pct,
            cycle_count,
            current_capacity,
            max_capacity,
            voltage,
            cell_voltage,
            min_pack_voltage,
            max_pack_voltage,
            battery_health_metric,
            chemical_weighted_ra,
        ]

        # Check if file exists
        file_exists = os.path.isfile(CSV_FILE)

        # Write to CSV
        with open(CSV_FILE, mode='a', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)

            # Write header if file doesn't exist
            if not file_exists:
                writer.writerow(headers)
                print(f"Created new CSV file: {CSV_FILE}")

            # Write data row
            writer.writerow(data_row)
            print(f"Data appended to {CSV_FILE}")

        # Print summary to console
        print(f"Battery Design Capacity: {design_capacity} mAh")
        print(f"Battery Nominal Charge Capacity: {nominal_charge_capacity} mAh")
        if health_pct:
            print(f"Battery Health (calculated): {health_pct}%")
        if cycle_count:
            print(f"Battery Cycle Count: {cycle_count}")
        if current_capacity:
            print(f"Battery Current Capacity: {current_capacity} mAh")
        if max_capacity:
            print(f"Battery Max Capacity: {max_capacity} mAh")
        if voltage:
            print(f"Battery Voltage: {voltage} mV")
        if cell_voltage:
            print(f"Battery Cell Voltage: {cell_voltage} mV")
        if min_pack_voltage:
            print(f"Battery Minimum Pack Voltage: {min_pack_voltage} mV")
        if max_pack_voltage:
            print(f"Battery Maximum Pack Voltage: {max_pack_voltage} mV")
        if battery_health_metric:
            print(f"Battery Health Metric: {battery_health_metric}")
        if chemical_weighted_ra:
            print(f"Battery Chemical Weighted Internal Resistance: {chemical_weighted_ra} mOhms")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
