from google.cloud.firestore_v1.document import DocumentSnapshot


def doc_to_dict(doc: DocumentSnapshot) -> dict | None:
    if not doc.exists:
        return None
    data = doc.to_dict()
    data["id"] = doc.id
    return data
