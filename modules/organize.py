
import pandas as pd
import re


# Measurement names found in the original notebook
MEASUREMENT_SUFFIXES = {
    "consumo_di_corrente": "Current consumption",
    "this_month_s_consumption": "Monthly consumption",
    "today_s_consumption": "Daily consumption",
    "power_protection": "Power protection",
    "turn_off_in": "Turn-off timer",
    "auto_off_enabled": "Automatic shutoff",
    "auto_update_enabled": "Automatic update",
    "cloud_connection": "Cloud connection",
    "signal_level": "Signal level",
    "auto_off_at": "Automatic shutoff time",
    "overloaded": "Overload status",
    "tensione": "Voltage",
    "corrente": "Current",
    "batteria": "Battery level",
    "identifica": "Identify button",
    "led": "LED"
}


def extract_information(entity_id):

    # Handle missing entity names
    if pd.isna(entity_id):
        return {
            "Office": "",
            "Position": "",
            "Device": "Unknown",
            "Device ID": "",
            "Measurement": "Unclassified",
            "Domain": ""
        }

    # Separate domain and entity name
    if "." in entity_id:
        domain, name = entity_id.split(".", 1)
    else:
        domain = ""
        name = entity_id

    office = ""
    position = ""

    # Identify office and position
    match = re.search(r'_(\d+)_(\d+)(?:_|$)', name)

    if match:
        office = match.group(1)
        position = match.group(2)

    else:
        match = re.search(r'_office(\d+)', name)

        if match:
            office = match.group(1)

    # Remove duplicate suffixes
    name = re.sub(
        r'_(batteria|identifica)_\d+$',
        r'_\1',
        name
    )

    # Identify the measurement
    measurement = ""

    for suffix, label in sorted(
        MEASUREMENT_SUFFIXES.items(),
        key=lambda item: -len(item[0])
    ):

        if name.endswith("_" + suffix):

            name = name[:-(len(suffix) + 1)]
            measurement = label
            break

    # Remove trailing numerical identifiers
    name = re.sub(r"_\d+$", "", name)

    # Preserve individual device identity
    device_id = name

    # Identify the device category
    device_names = {
        "window": "Window",
        "door": "Door",
        "thermal": "Thermal device",
        "visual": "Visual device",
        "heater": "Heater",
        "smartplug": "Smartplug",
        "computer": "Computer"
    }

    device = name

    for prefix, label in device_names.items():

        if name.startswith(prefix):
            device = label
            break

    if device == name:
        device = name.replace("_", " ").title()

    # Identify the domain
    domain_names = {
        "sensor": "Sensor",
        "binary_sensor": "Binary sensor",
        "switch": "Switch",
        "button": "Button",
        "number": "Number setting"
    }

    domain_label = domain_names.get(domain, domain)

    # Fallback for unrecognised measurements
    if not measurement:

        if domain == "binary_sensor":
            measurement = "State"

        else:
            measurement = domain_label or "Unclassified"

    return {
        "Office": office,
        "Position": position,
        "Device": device,
        "Device ID": device_id,
        "Measurement": measurement,
        "Domain": domain_label
    }


# Test the function when this file is run directly
if __name__ == "__main__":

    test_sensors = [
        "sensor.window_office15_batteria",
        "sensor.door_office15_batteria",
        "number.thermal_15_2_turn_off_in",
        "number.thermal_15_2_power_protection",
        "sensor.thermal_15_2_signal_level",
        "sensor.computer_francesco_signal_level"
    ]

    for sensor in test_sensors:

        print("\nOriginal:", sensor)
        print(extract_information(sensor))


def organize_data(df):

    required_columns = ["entity_id", "state", "last_changed"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")

    # Identify each unique sensor once
    unique_entities = df["entity_id"].dropna().unique()

    entity_info = {
        entity: extract_information(entity)
        for entity in unique_entities
    }

    # Preserve every original row
    data = df.copy()

    info = pd.DataFrame(
        data["entity_id"].map(entity_info).tolist(),
        index=data.index
    )

    data = pd.concat([data, info], axis=1)

    # Convert timestamps to date and time
    data["Timestamp"] = pd.to_datetime(
        data["last_changed"],
        utc=True,
        errors="coerce"
    )

    data["Date"] = data["Timestamp"].dt.strftime("%Y-%m-%d")
    data["Time"] = data["Timestamp"].dt.strftime("%H:%M:%S")

    # Give generic sensor types meaningful measurement names
    fallback_names = {
        "Binary sensor": "State",
        "Switch": "Unclassified",
        "Button": "Unclassified",
        "Number setting": "Unclassified",
        "Sensor": "Unclassified"
    }

    generic_mask = data["Measurement"] == data["Domain"]

    data.loc[generic_mask, "Measurement"] = (
        data.loc[generic_mask, "Domain"]
        .map(fallback_names)
        .fillna("Unclassified")
    )

    # Create a separate column for every measurement
    for measurement in MEASUREMENT_SUFFIXES.values():
        data[measurement] = data["state"].where(
            data["Measurement"] == measurement
        )

    # Include other measurement types, such as State and Unclassified
    for measurement in data["Measurement"].dropna().unique():
        if measurement not in data.columns:
            data[measurement] = data["state"].where(
                data["Measurement"] == measurement
            )

    # Identify unclassified records
    unclassified = data[
        data["Measurement"] == "Unclassified"
    ].copy()
        # Convert important measurement columns into numerical values
    
    numeric_columns = [
        "Current consumption",
        "Voltage",
        "Current",
        "Daily consumption",
        "Monthly consumption",
        "Battery level",
        "Signal level"
    ]

    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(
                data[column],
                errors="coerce"
            )
    # Define the order of the output columns
    column_order = [
        "Date",
        "Time",
        "Office",
        "Position",
        "Device",
        "Device ID",

        # Main measurements
        "Current consumption",
        "Voltage",
        "Current",
        "Daily consumption",
        "Monthly consumption",
        "Battery level",
        "Signal level",

        # Device status and settings
        "State",
        "Overload status",
        "Power protection",
        "Automatic shutoff",
        "Automatic shutoff time",
        "Turn-off timer",
        "Cloud connection",
        "Automatic update",
        "LED",
        "Identify button",
        "Unclassified"
    ]

    # Keep only the requested columns that actually exist
    column_order = [
        column for column in column_order
        if column in data.columns
    ]

    # Arrange the final CSV columns
    data = data[column_order].copy()

    # Remove columns that contain no values
    data = data.dropna(axis=1, how="all")

 
    # No records are flagged as conflicts
    conflicts = pd.DataFrame(columns=data.columns)

    # Return all three datasets for compatibility with the app
    return data, unclassified, conflicts