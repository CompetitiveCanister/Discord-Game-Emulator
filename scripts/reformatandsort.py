import json
import sys
from pathlib import Path


def reformat_game_data(data):
    """Takes raw game data and returns a cleaned, reformatted list."""
    reformatted_data = []

    for item in data:
        executables = item.get("executables", [])
        if not executables:
            continue

        names = [item["name"]]

        names_lower = [item["name"].lower()]

        if "aliases" in item and item["aliases"]:
            for alias in item["aliases"]:
                if alias.lower() not in names_lower:
                    names.append(alias)
                    names_lower.append(alias.lower())

        exe_value = None

        for exe in executables:
            if exe["name"].lower().endswith(".exe"):
                exe_value = exe["name"]
                break

        if not exe_value and executables:
            exe_value = executables[0]["name"]

        if exe_value:
            exe_value = exe_value.replace("/", "\\")

        reformatted_data.append({
            "names": names,
            "exe": exe_value,
        })

    return reformatted_data


def sort_game_data(data):
    """Takes reformatted game data and returns it sorted alphabetically."""
    def get_sort_key(item):
        names = item.get("names", [])
        if not names:
            return (2, "")

        primary_name = names[0]
        if not primary_name:
            return (2, "")

        clean_name = primary_name.lstrip()
        if not clean_name:
            return (2, "")

        sort_name = clean_name
        for i, char in enumerate(clean_name):
            if char.isalnum():
                sort_name = clean_name[i:]
                break

        is_foreign = not sort_name[0].isascii()

        return (is_foreign, sort_name.lower())

    return sorted(data, key=get_sort_key)


def process_games(input_filepath, output_filepath):
    input_path = Path(input_filepath)
    output_path = Path(output_filepath)

    try:
        with input_path.open("r", encoding="utf-8") as infile:
            raw_data = json.load(infile)

        print("Reformatting data...")
        reformatted_data = reformat_game_data(raw_data)

        print("Sorting data...")
        final_data = sort_game_data(reformatted_data)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as outfile:
            json.dump(final_data, outfile, indent=2, ensure_ascii=False)
            outfile.write("\n")

        print(f"Success! Reformatted and sorted JSON saved to {output_path}")

    except FileNotFoundError:
        print(f"Error: Could not find the file '{input_path}'", file=sys.stderr)
        raise


if __name__ == "__main__":
    input_file = sys.argv[1] if len(sys.argv) > 1 else "detectable.json"
    output_file = sys.argv[2] if len(sys.argv) > 2 else "output.json"

    process_games(input_file, output_file)
