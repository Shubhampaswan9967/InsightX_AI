
def build_table_context(tables, relationships=None):

    context = "AVAILABLE BUSINESS DATA TABLES\n\n"

    for table_name, df in tables.items():

        context += f"TABLE NAME: {table_name}\n"

        context += "COLUMNS:\n"

        for column in df.columns:

            context += (
                f"- {column} "
                f"(Data Type: {df[column].dtype})\n"
            )

        context += f"\nTOTAL ROWS: {len(df)}\n"

        context += "\nSAMPLE DATA:\n"

        context += df.head(3).to_string(index=False)

        context += "\n\n" + "-" * 50 + "\n\n"

    context += "\nCONFIRMED TABLE RELATIONSHIPS:\n"

    if relationships:

        for rel in relationships:

            context += (
                f"{rel['source_table']}.{rel['source_column']} "
                f"-> "
                f"{rel['target_table']}.{rel['target_column']}\n"
            )

    else:

        context += "No confirmed relationships available.\n"

    return context
