"""Example usage of the Multimodal RAG Search Engine API"""
import requests
import json

BASE_URL = "http://localhost:8000/api/v1"


def ingest_file(file_path: str, metadata: dict = None):
    """Example: Ingest a file"""
    url = f"{BASE_URL}/ingest"
    
    with open(file_path, 'rb') as f:
        files = {'file': f}
        data = {'metadata': json.dumps(metadata or {})}
        response = requests.post(url, files=files, data=data)
    
    print(f"Ingest Response: {response.json()}")
    return response.json()


def search(query: str, top_k: int = 5):
    """Example: Search across documents"""
    url = f"{BASE_URL}/search"
    params = {
        'query': query,
        'top_k': top_k
    }
    response = requests.get(url, params=params)
    
    print(f"Search Results:")
    results = response.json()
    for i, result in enumerate(results['results'], 1):
        print(f"\n{i}. Score: {result['score']:.4f}")
        print(f"   Content: {result['content'][:200]}...")
        print(f"   Document ID: {result['document_id']}")
    
    return results


def list_documents():
    """Example: List all documents"""
    url = f"{BASE_URL}/documents"
    response = requests.get(url)
    
    print(f"Documents: {response.json()}")
    return response.json()


if __name__ == "__main__":
    print("Multimodal RAG Search Engine - Example Usage\n")
    
    # Example 1: Ingest a file
    print("=" * 50)
    print("Example 1: Ingesting a file")
    print("=" * 50)
    # Uncomment and provide a file path:
    # ingest_file("path/to/your/file.pdf", metadata={"title": "Test Document"})
    
    # Example 2: Search
    print("\n" + "=" * 50)
    print("Example 2: Searching")
    print("=" * 50)
    # search("your search query", top_k=5)
    
    # Example 3: List documents
    print("\n" + "=" * 50)
    print("Example 3: Listing documents")
    print("=" * 50)
    # list_documents()
