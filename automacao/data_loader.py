import os
import re
import unicodedata
import pandas as pd
import xmltodict

CANONICAL_COLUMNS = {
    "produto": ["produto", "product", "nome do produto", "nomeproduto", "nome_produto"],
    "fornecedor": ["fornecedor", "supplier", "vendor", "fornecedora"],
    "categoria": ["categoria", "category", "categoria de produto", "tipo"],
    "valorUnitario": ["valorunitario", "valor unitario", "valor_unitario", "unit price", "price"],
    "observacao": ["observacao", "observação", "observacoes", "observações", "notes", "note"],
    "notificar": [
        "notificar",
        "notificar cada venda",
        "notificar a cada venda",
        "notify",
        "notificar?",
        "notificar cada venda?",
        "notificar a cada venda?",
    ],
}

REQUIRED_FIELDS = ["produto", "fornecedor", "categoria", "valorUnitario", "notificar"]


def _clean_header(text: str) -> str:
    if text is None:
        return ""
    text = str(text).strip().lower()
    text = unicodedata.normalize("NFKD", text)
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = re.sub(r"[^a-z0-9]+", "", text)
    return text


def normalize_column_name(column_name: str) -> str:
    name = _clean_header(column_name)
    for canonical, aliases in CANONICAL_COLUMNS.items():
        for alias in aliases:
            normalized_alias = _clean_header(alias)
            if name == normalized_alias:
                return canonical
    return None


def detect_file_type(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext in [".xlsx", ".xls"]:
        return "excel"
    if ext == ".xml":
        return "xml"
    raise ValueError(f"Formato de arquivo não suportado: {ext}")


def load_excel(path: str) -> pd.DataFrame:
    return pd.read_excel(path, engine="openpyxl" if path.lower().endswith(".xlsx") else None)


def _find_records_in_xml(node):
    if isinstance(node, list):
        if all(isinstance(item, dict) for item in node):
            return node
        for item in node:
            result = _find_records_in_xml(item)
            if result is not None:
                return result
        return None
    if isinstance(node, dict):
        for value in node.values():
            result = _find_records_in_xml(value)
            if result is not None:
                return result
    return None


def load_xml(path: str) -> pd.DataFrame:
    with open(path, "r", encoding="utf-8") as xml_file:
        data = xmltodict.parse(xml_file.read())

    records = _find_records_in_xml(data)
    if records is None:
        raise ValueError("Não foi possível encontrar registros no XML")

    records = [dict(record) for record in records]
    return pd.DataFrame(records)


def normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    renamed = {}
    for original in df.columns:
        canonical = normalize_column_name(original)
        if canonical:
            renamed[original] = canonical

    if not renamed:
        raise ValueError("Nenhuma coluna compatível encontrada no arquivo de dados")

    df = df.rename(columns=renamed)
    missing = [field for field in REQUIRED_FIELDS if field not in df.columns]
    if missing:
        raise ValueError(f"Colunas obrigatórias ausentes: {', '.join(missing)}")

    if "observacao" not in df.columns:
        df["observacao"] = ""

    return df


def normalize_notificar(value) -> str:
    if value is None:
        return "nao"
    text = str(value).strip().lower()
    if text in {"sim", "s", "yes", "y", "1", "true", "verdadeiro"}:
        return "sim"
    if text in {"nao", "não", "n", "no", "0", "false", "falso"}:
        return "nao"
    # fallback: aceita também valores numéricos
    try:
        if float(text) > 0:
            return "sim"
    except Exception:
        pass
    return "nao"


def load_data(path: str) -> list[dict]:
    file_type = detect_file_type(path)
    if file_type == "excel":
        df = load_excel(path)
    elif file_type == "xml":
        df = load_xml(path)
    else:
        raise ValueError(f"Tipo de arquivo desconhecido: {file_type}")

    df = normalize_dataframe(df)
    records = []
    for _, row in df.iterrows():
        registro = {
            "produto": str(row.get("produto", "")).strip(),
            "fornecedor": str(row.get("fornecedor", "")).strip(),
            "categoria": str(row.get("categoria", "")).strip(),
            "valorUnitario": row.get("valorUnitario", ""),
            "observacao": str(row.get("observacao", "")).strip(),
            "notificar": normalize_notificar(row.get("notificar", "")),
        }
        if pd.isna(registro["valorUnitario"]):
            registro["valorUnitario"] = ""
        records.append(registro)

    return records
