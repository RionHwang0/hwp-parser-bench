"""LlamaIndex's plain-text reader for HWP documents."""

NAME = "llama-index-hwp"
FORMATS = ("hwp",)
PACKAGE = "llama-index-readers-hwp"


def convert(path, work):
    from llama_index.readers.hwp import HWPReader

    documents = HWPReader().load_data(file=path)
    return "\n".join(document.text for document in documents), "markdown"
