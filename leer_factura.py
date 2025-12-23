import pandas as pd
from tabulate import tabulate


class ProformaProcessor:
    def __init__(self, file_path):
        self.file_path = file_path
        self.df = None
        self.items = []

    def load_data(self):
        
        try:
            df_raw = pd.read_excel(self.file_path, header=None)
            header_row = None

            for i in range(len(df_raw)):
                fila = df_raw.iloc[i].astype(str).str.upper()
                if fila.str.contains("ITEM NO").any():
                    header_row = i
                    break

            if header_row is None:
                raise ValueError("No se encontró la fila de encabezados 'ITEM NO.'")

            self.df = pd.read_excel(self.file_path, header=header_row)
            return True

        except Exception as e:
            print(f"❌ Error al cargar el archivo: {e}")
            return False

    def process_items(self):
        
        
        item_actual = None

        for _, fila in self.df.iterrows():
            item_no = fila.get("ITEM NO.")
            description = str(fila.get("DESCRIPTION", "")).strip()
            total_amount = fila.get("TOTAL AMOUNT")

            if "TOTAL" in description.upper() and pd.isna(item_no):
                continue

            
            if pd.notna(item_no):

                if pd.isna(total_amount) or total_amount == 0:
                    item_actual = None
                    continue

                item_actual = {
                    "ITEM": item_no,
                    "DESCRIPTION": description[:50] + "..." if len(description) > 50 else description,
                    "QTY": fila.get("QUANTTIY\n(UNIT)"),
                    "PRICE": fila.get("FOB QINGDAO\nUNIT PRICE\nPER UNIT"),
                    "TOTAL": total_amount,
                    "EXTRAS": []
                }

                self.items.append(item_actual)

          
            elif item_actual and pd.notna(fila.get("DESCRIPTION")):
                extra_name = str(fila.get("DESCRIPTION")).strip()
                extra_price = fila.get("TOTAL AMOUNT")

                if extra_name and pd.notna(extra_price):
                    item_actual["EXTRAS"].append(
                        f"{extra_name} (${extra_price:.2f})"
                    )

    def display_results(self):
       
        if not self.items:
            print("No hay datos para mostrar.")
            return

        table_data = []

        for item in self.items:
            extras_str = "\n".join(item["EXTRAS"]) if item["EXTRAS"] else "---"

            table_data.append([
                item["ITEM"],
                item["DESCRIPTION"],
                item["QTY"],
                f"{item['PRICE']:.2f}" if isinstance(item["PRICE"], (int, float)) else item["PRICE"],
                f"{item['TOTAL']:.2f}" if isinstance(item["TOTAL"], (int, float)) else item["TOTAL"],
                extras_str
            ])

        headers = [
            "ITEM",
            "DESCRIPTION",
            "QTY",
            "UNIT PRICE",
            "TOTAL AMOUNT",
            "EXTRAS / OPTIONS"
        ]

        print("\n" + "=" * 100)
        print(f"RESUMEN DE PROFORMA: {self.file_path}".center(100))
        print("=" * 100 + "\n")

        print(
            tabulate(
                table_data,
                headers=headers,
                tablefmt="grid",
                maxcolwidths=[None, 40, None, None, None, 40]
            )
        )

        print(f"\n Procesamiento finalizado: {len(self.items)} items detectados.\n")


if __name__ == "__main__":
    archivo = "HBO 5887-7 PROFORMA INVOICE-2.xlsx"

    processor = ProformaProcessor(archivo)

    if processor.load_data():
        processor.process_items()
        processor.display_results()
