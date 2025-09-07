import firebase_admin
from firebase_admin import firestore
import pandas as pd


def clean_data(doc_dict):
    fields_to_remove = ["embedding", "isEmbedded", "startDate", "endDate"]
    for field in fields_to_remove:
        doc_dict.pop(field, None)

    if "sourceFileUri" in doc_dict and doc_dict["sourceFileUri"]:
        if doc_dict["sourceFileUri"].startswith("gs://"):
            gs_url = doc_dict["sourceFileUri"]
            bucket_and_path = gs_url.replace("gs://", "")
            doc_dict["sourceFileUri"] = (
                f"https://storage.googleapis.com/{bucket_and_path}"
            )

    return doc_dict


def export_products():
    firebase_admin.initialize_app()
    db = firestore.client()

    docs = db.collection("products").stream()

    data = []
    for doc in docs:
        doc_dict = doc.to_dict()
        doc_dict["id"] = doc.id
        cleaned_doc = clean_data(doc_dict)
        data.append(cleaned_doc)

    df = pd.DataFrame(data)
    df.to_csv("export.csv", index=False)


if __name__ == "__main__":
    export_products()
