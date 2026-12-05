
def create_er_diagram(tables, relationships):

    dot = """
    digraph ERDiagram {
        rankdir=LR;
        node [shape=record, style=filled, fillcolor=lightblue];
        edge [color=blue, arrowhead=crow];
    """

    # Create table nodes
    for table_name, df in tables.items():

        columns = "\\l".join(
            str(column) for column in df.columns
        ) + "\\l"

        safe_table_name = (
            table_name.replace('"', '\\"')
            .replace("{", "\\{")
            .replace("}", "\\}")
            .replace("|", "\\|")
        )

        safe_columns = (
            columns.replace('"', '\\"')
            .replace("{", "\\{")
            .replace("}", "\\}")
            .replace("|", "\\|")
        )

        dot += (
            f'"{safe_table_name}" '
            f'[label="{{{safe_table_name}|{safe_columns}}}"];'
        )

    # Create relationship connections
    for rel in relationships:

        source = rel["source_table"]
        target = rel["target_table"]

        source_col = rel["source_column"]
        target_col = rel["target_column"]

        dot += (
            f'"{source}" -> "{target}" '
            f'[label="{source_col} = {target_col}"];'
        )

    dot += "}"

    return dot
