import pymupdf
import re
from pathlib import Path
from datetime import datetime
import pandas as pd

# DIRECTORIO DE TRABAJO

carpeta = Path.home() / "Downloads"

carpeta_liquidaciones = carpeta / "LIQUIDACIONES"

carpeta_liquidaciones.mkdir(parents=True, exist_ok=True)

datos = []
errores = []

# BUSCAR PDF EN CARPETAS Y SUBCARPETAS

for archivo in list(carpeta.rglob("*.pdf")):

    try:
        with pymupdf.open(archivo) as pdf:

            pagina = pdf[0]
            texto = str(pagina.get_text("text"))

            # Extraer sector del vendedor
            area = pymupdf.Rect(
                pagina.rect.width / 2,
                0,
                pagina.rect.width,
                pagina.rect.height
            )

            texto_vendedor = str(
                pagina.get_text("text", clip=area, sort=True)
            )

        # IDENTIFICAR DOCUMENTO

        if "LIQUIDACIÓN PRIMARIA" in texto:

            categoria = "LPG"

            if "Ajuste unificado" in texto:
                tipo = "AJUSTE LPG"
            else:
                tipo = "LPG"

        elif "LIQUIDACIÓN SECUNDARIA" in texto:

            categoria = "LSG"

            if "AJUSTE POR COE" in texto:
                tipo = "AJUSTE LSG"
            else:
                tipo = "LSG"

        else:
            continue

        # EXTRAER FECHA

        fecha_match = re.search(
            r"(\d{2}/\d{2}/\d{4}),", texto
        )

        if not fecha_match:
            raise ValueError("Fecha no encontrada")

        fecha = datetime.strptime(
            fecha_match.group(1), "%d/%m/%Y"
        )

        # EXTRAER COE

        coe_match = re.search(
            r"C\.O\.E\.:\s*(\d+)", texto
        )

        if not coe_match:
            raise ValueError("COE no encontrado")

        coe = coe_match.group(1)

        # EXTRAER COE ORIGINAL

        coe_original_match = re.search(
            r"COE ORIGINAL:\s*(\d+)", texto
        )

        coe_original = (
            coe_original_match.group(1)
            if coe_original_match else None
        )

        # EXTRAER VENDEDOR

        vendedor_match = re.search(
            r"Razón Social:\s*(.*?)\s*Domicilio:",
            texto_vendedor,
            re.DOTALL
        )

        if not vendedor_match:
            raise ValueError("Vendedor no encontrado")

        vendedor = vendedor_match.group(1)

        vendedor = " ".join(vendedor.split()).upper()

        # LIMPIAR CARACTERES NO PERMITIDOS

        vendedor_nombre = re.sub(
            r'[<>:"/\\|?*]', "", vendedor
        )

        # CREAR CARPETAS SEGÚN TIPO Y PERIODO

        periodo = fecha.strftime("%m-%Y")

        destino = carpeta_liquidaciones / categoria / periodo

        destino.mkdir(parents=True, exist_ok=True)

        # GENERAR NUEVO NOMBRE

        nombre = (
            f"{fecha:%Y%m%d} - {coe} - "
            f"{tipo} - {vendedor_nombre}.pdf"
        )

        nueva_ruta = destino / nombre

        # MOVER Y RENOMBRAR ARCHIVO

        if archivo != nueva_ruta:

            if nueva_ruta.exists():
                raise FileExistsError(
                    f"Ya existe el archivo: {nueva_ruta}"
                )

            archivo.rename(nueva_ruta)

            print(f"Movido: {nombre}")

        else:
            print(f"Ya organizado: {nombre}")

        # GUARDAR INFORMACIÓN

        datos.append({
            "Fecha": fecha,
            "COE": coe,
            "Tipo": tipo,
            "Vendedor": vendedor,
            "COE Original": coe_original,
            "Archivo": nueva_ruta.name,
            "Ruta": str(nueva_ruta)
        })

    except Exception as error:

        errores.append({
            "Archivo": str(archivo),
            "Error": str(error)
        })

        print(f"Error: {archivo.name} - {error}")

# CREAR DATAFRAME

columnas = [
    "Fecha",
    "COE",
    "Tipo",
    "Vendedor",
    "COE Original",
    "Archivo",
    "Ruta"
]

df = pd.DataFrame(datos, columns=columnas)

# ORDENAR POR FECHA Y VENDEDOR

df = df.sort_values(["Fecha", "Vendedor"])

# VERIFICAR SI EXISTE LA LIQUIDACIÓN ORIGINAL

liquidaciones = set(
    df.loc[df["Tipo"].isin(["LPG", "LSG"]), "COE"]
)

def estado_ajuste(fila):

    if fila["Tipo"] in ["LPG", "LSG"]:
        return "No corresponde"

    if pd.isna(fila["COE Original"]):
        return "COE original no encontrado"

    if fila["COE Original"] in liquidaciones:
        return "Liquidación encontrada"

    return "Liquidación no encontrada"


df["Estado Ajuste"] = df.apply(estado_ajuste, axis=1)

# EXPORTAR A EXCEL

destino_excel = carpeta_liquidaciones / "LIQUIDACIONES.xlsx"

with pd.ExcelWriter(
    destino_excel,
    engine="openpyxl",
    datetime_format="DD/MM/YYYY"
) as writer:

    df.to_excel(
        writer,
        sheet_name="LIQUIDACIONES",
        index=False
    )

    pd.DataFrame(
        errores,
        columns=["Archivo", "Error"]
    ).to_excel(
        writer,
        sheet_name="ERRORES",
        index=False
    )

# RESUMEN FINAL

print("\n" + "=" * 60)
print("PROCESO FINALIZADO")
print("=" * 60)

print(f"Documentos procesados: {len(df)}")
print(f"Liquidaciones LPG: {len(df[df['Tipo'] == 'LPG'])}")
print(f"Ajustes LPG: {len(df[df['Tipo'] == 'AJUSTE LPG'])}")
print(f"Liquidaciones LSG: {len(df[df['Tipo'] == 'LSG'])}")
print(f"Ajustes LSG: {len(df[df['Tipo'] == 'AJUSTE LSG'])}")
print(f"Errores: {len(errores)}")
print(f"Excel generado: {destino_excel}")

input("\nPresione Enter para cerrar...")