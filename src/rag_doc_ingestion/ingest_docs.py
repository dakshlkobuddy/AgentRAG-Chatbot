import logging
import os

import chromadb
from llama_index.core import VectorStoreIndex, SimpleDirectoryReader, StorageContext
from llama_index.core.node_parser import SimpleNodeParser
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore

from src.rag_doc_ingestion.config.doc_ingestion_settings import DocIngestionSettings


# ✅ Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# ✅ Load environment settings
settings = DocIngestionSettings()

# ✅ Load embedding model
logger.info("Loading HuggingFace embedding model...")
embed_model = HuggingFaceEmbedding()


def build_vector_store_from_documents():
    logger.info("Starting vector store ingestion process.")

    try:
        docs_dir_path = settings.DOCUMENTS_DIR
        vector_store_path = settings.VECTOR_STORE_DIR
        collection_name = settings.COLLECTION_NAME

        logger.info(f"Loading documents from directory: {docs_dir_path}")

        # ✅ 1. Count how many PDFs exist before loading
        all_pdf_files = [
            f for f in os.listdir(docs_dir_path)
            if f.lower().endswith(".pdf")
        ]
        logger.info(f"📂 Total PDFs found in folder: {len(all_pdf_files)}")

        # ✅ 2. Load documents safely (NO silent skipping)
        loader = SimpleDirectoryReader(input_dir=docs_dir_path)
        documents = loader.load_data()

        # ✅ 3. Print successfully loaded files
        loaded_sources = set()
        for doc in documents:
            source = doc.metadata.get("file_name") or doc.metadata.get("source")
            loaded_sources.add(source)

        logger.info("✅ Successfully loaded PDFs:")
        for src in loaded_sources:
            logger.info(f"   → {src}")

        # ✅ 4. Find which files FAILED
        failed_files = set(all_pdf_files) - set(
            os.path.basename(src) for src in loaded_sources if src
        )

        if failed_files:
            logger.warning("❌ These PDFs FAILED to load and were NOT embedded:")
            for fail in failed_files:
                logger.warning(f"   → {fail}")
        else:
            logger.info("✅ All PDFs were successfully loaded!")

        # ✅ 5. Parse into nodes
        parser = SimpleNodeParser.from_defaults(chunk_size=1024, chunk_overlap=50)
        logger.info("Parsing documents into nodes...")
        nodes = parser.get_nodes_from_documents(documents)

        logger.info(f"✅ Parsed {len(nodes)} total nodes.")

        # ✅ 6. Initialize ChromaDB
        logger.info(f"Initializing ChromaDB persistent client at: {vector_store_path}")
        db = chromadb.PersistentClient(path=vector_store_path)

        chroma_collection = db.get_or_create_collection(name=collection_name)
        logger.info(f"Using Chroma collection: {collection_name}")

        vector_store = ChromaVectorStore(chroma_collection=chroma_collection)

        storage_context = StorageContext.from_defaults(vector_store=vector_store)

        # ✅ 7. Build or update vector index
        logger.info("Building vector store index...")
        index = VectorStoreIndex(
            nodes=nodes,
            storage_context=storage_context,
            vector_store=vector_store,
            embed_model=embed_model
        )

        # ✅ 8. FINAL DATABASE VERIFICATION
        total_vectors = chroma_collection.count()
        logger.info(f"✅ Total vectors now stored in ChromaDB: {total_vectors}")

        # ✅ 9. Final Report
        logger.info("========== FINAL INGESTION REPORT ==========")
        logger.info(f"📂 PDFs in folder        : {len(all_pdf_files)}")
        logger.info(f"✅ PDFs loaded            : {len(loaded_sources)}")
        logger.info(f"🧩 Total text chunks      : {len(nodes)}")
        logger.info(f"📦 Total vectors in DB    : {total_vectors}")
        logger.info("==========================================")

        if failed_files:
            logger.warning("⚠️ WARNING: Some PDFs were NOT embedded. Fix them before production!")

        logger.info("✅ Vector store build successfully.")
        return 0

    except Exception as e:
        logger.error(f"❌ Fatal error during vector store build: {e}")
        return 1


if __name__ == "__main__":
    build_vector_store_from_documents()
