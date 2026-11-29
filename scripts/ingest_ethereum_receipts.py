
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import chromadb
from openai import OpenAI

from config import (
    API_KEY,
    BASE_URL,
    EMBEDDING_MODEL,
    CHROMA_PATH,
    COLLECTION_NAME,
    API_TIMEOUT,
)


# --------------------------------------------------
# Configuration
# --------------------------------------------------

BATCH_SIZE = 3

SOURCE_URL = (
    "https://ethereum.org/en/developers/docs/apis/json-rpc/"
    "#eth_gettransactionreceipt"
)

DOCUMENT_ID = "ethereum_receipts"


# --------------------------------------------------
# Knowledge chunks
# --------------------------------------------------

CHUNKS = [
    {
        "id": "ethereum_receipts_001",
        "text": """
Ethereum Transaction Receipts

An Ethereum transaction receipt is a record produced after a
transaction has been included in a block and executed. Applications
can retrieve a receipt using the JSON-RPC method
eth_getTransactionReceipt, supplying the transaction hash.

The method returns null when no receipt is available, for example
when a transaction is still pending or the transaction hash is
unknown to the node. Once available, the receipt provides information
about the transaction's execution and its inclusion in a block.

Common receipt fields include transactionHash, transactionIndex,
blockHash, blockNumber, from, to, cumulativeGasUsed, gasUsed,
effectiveGasPrice, logs, logsBloom, status, and type.
The contractAddress field identifies a newly created contract when
the transaction creates a contract; otherwise it is null.

The gasUsed field reports the gas consumed by this transaction.
The cumulativeGasUsed field reports the cumulative gas consumed by
all transactions in the block up to and including this transaction.
These two fields must not be confused.

A receipt confirms that the transaction was included and processed
in a particular block, but receipt availability alone does not
guarantee that the block is finalized.
""".strip(),
    },
    {
        "id": "ethereum_receipts_002",
        "text": """
Ethereum Transaction Receipt Status: Success and Failure

The status field in an Ethereum transaction receipt indicates
whether the transaction's EVM execution succeeded or failed.
Under the post-Byzantium receipt format, status is represented as
a hexadecimal quantity:

0x1 means successful execution.
0x0 means failed execution.

A transaction can be included in a block even when its execution
fails. Therefore, block inclusion must not be confused with
successful execution. To determine the execution outcome, inspect
the transaction receipt's status field.

When execution reverts, the state changes made by that transaction
are rolled back. Gas consumed during execution is still charged.
The amount consumed depends on the failure: an explicit revert
generally consumes gas up to the point of the revert, while an
out-of-gas failure consumes the transaction's available gas limit.

Logs emitted during an execution that reverts are also rolled back
and do not appear as successful transaction logs in the receipt.

The receipt status indicates execution success or failure. It does
not independently indicate whether the containing block has reached
consensus finality.
""".strip(),
    },
    {
        "id": "ethereum_receipts_003",
        "text": """
Ethereum Transaction Receipts: Gas, Logs, and Finality

An Ethereum transaction receipt contains useful information for
analyzing transaction execution, fees, emitted events, and block
inclusion.

The gasUsed field reports the gas consumed by the individual
transaction. The effectiveGasPrice field reports the effective
per-unit gas price paid by the transaction. The transaction fee
can generally be calculated as:

Transaction fee = gasUsed * effectiveGasPrice

The cumulativeGasUsed field is different: it represents the total
gas consumed in the block up to and including the transaction.

The logs field contains event logs emitted during successful
execution. Smart contracts use events to make information about
their operations available to external applications. The logsBloom
field is a bloom filter that helps identify whether a block or
transaction may contain logs matching particular criteria.

The blockHash and blockNumber fields identify the block that
contains the transaction. However, inclusion in a block does not
by itself mean that the block is finalized. A block may be affected
by a chain reorganization before finality.

For reliable transaction analysis, check the receipt status to
determine execution success, inspect gasUsed and effectiveGasPrice
to analyze fees, and separately consider the block's confirmation
and finality status.
""".strip(),
    },
]


# --------------------------------------------------
# Main ingestion process
# --------------------------------------------------

def main():

    print("Connecting to embedding API...")

    api_client = OpenAI(
        base_url=BASE_URL,
        api_key=API_KEY,
        timeout=API_TIMEOUT,
    )

    print("Connecting to ChromaDB...")

    db = chromadb.PersistentClient(path=str(CHROMA_PATH))
    collection = db.get_collection(name=COLLECTION_NAME)

    initial_count = collection.count()

    print("Initial collection count:", initial_count)

    ids = [chunk["id"] for chunk in CHUNKS]

    existing = collection.get(
        ids=ids,
        include=[],
    )["ids"]

    if existing:
        raise RuntimeError(
            f"These chunk IDs already exist: {existing}. "
            "No records were added."
        )

    documents = [chunk["text"] for chunk in CHUNKS]

    print("Generating embeddings...")

    response = api_client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=documents,
    )

    embeddings = [
        item.embedding
        for item in sorted(response.data, key=lambda x: x.index)
    ]

    metadatas = [
        {
            "document_id": DOCUMENT_ID,
            "source": DOCUMENT_ID,
            "source_url": SOURCE_URL,
            "title": "Ethereum Transaction Receipts",
            "chunk_index": index,
        }
        for index in range(len(CHUNKS))
    ]

    print("Adding receipt knowledge to ChromaDB...")

    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    final_count = collection.count()

    print("\nIngestion completed.")
    print("Records before:", initial_count)
    print("Records added:", len(CHUNKS))
    print("Records after:", final_count)

    if final_count != initial_count + len(CHUNKS):
        raise RuntimeError(
            "Unexpected collection count after ingestion."
        )

    print("\nAdded chunk IDs:")
    for chunk_id in ids:
        print("-", chunk_id)


if __name__ == "__main__":
    main()
