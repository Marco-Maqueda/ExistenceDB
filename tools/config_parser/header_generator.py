def generate(config: dict, output_path: str = "config.h"):
    lines = [
        "/* AUTO-GENERATED CONFIGURATION - DO NOT EDIT */",
        "#ifndef DBMS_CONFIG_H",
        "#define DBMS_CONFIG_H",
        ""
    ]

    for key, value in config.items():
        # Simple recursive flattener or direct mapping
        if isinstance(value, (int, float)):
            lines.append(f"#define {key.upper()} {value}")
        elif isinstance(value, str):
            lines.append(f'#define {key.upper()} "{value}"')
        elif isinstance(value, bool):
            lines.append(f"#define {key.upper()} {'true' if value else 'false'}")

    lines.append("\n#endif")
    
    with open(output_path, "w") as f:
        f.write("\n".join(lines))
    print(f"Header generated at {output_path}")