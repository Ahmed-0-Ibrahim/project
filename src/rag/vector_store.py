"""
Vector Database Integration for RAG
Responsible Developer: Rahma Mohamed
Week 5-6: Implement RAG and performance improvement
"""

from typing import List, Dict, Optional
from abc import ABC, abstractmethod

class VectorStore(ABC):
    """
    Abstract base class for vector database operations
    Supports Pinecone and Weaviate
    """
    
    @abstractmethod
    def upsert(self, vectors: List[Dict], namespace: Optional[str] = None):
        """
        Upsert vectors into the database
        
        Args:
            vectors: List of dictionaries with 'id', 'values', and 'metadata'
            namespace: Optional namespace for organization
        """
        pass
    
    @abstractmethod
    def query(self, vector: List[float], top_k: int = 5, namespace: Optional[str] = None) -> List[Dict]:
        """
        Query similar vectors
        
        Args:
            vector: Query vector
            top_k: Number of results to return
            namespace: Optional namespace to search in
            
        Returns:
            List of similar vectors with metadata
        """
        pass
    
    @abstractmethod
    def delete(self, ids: List[str], namespace: Optional[str] = None):
        """Delete vectors by IDs"""
        pass

class PineconeVectorStore(VectorStore):
    """
    Pinecone vector database implementation
    """
    
    def __init__(self, api_key: str, environment: str, index_name: str):
        """
        Initialize Pinecone client
        
        Args:
            api_key: Pinecone API key
            environment: Pinecone environment
            index_name: Index name
        """
        try:
            import pinecone
            self.pinecone = pinecone
            pinecone.init(api_key=api_key, environment=environment)
            self.index = pinecone.Index(index_name)
            self.index_name = index_name
        except ImportError:
            raise ImportError("pinecone-client not installed. Install it with: pip install pinecone-client")
        except Exception as e:
            raise Exception(f"Failed to initialize Pinecone: {str(e)}")
    
    def upsert(self, vectors: List[Dict], namespace: Optional[str] = None):
        """Upsert vectors to Pinecone"""
        try:
            formatted_vectors = []
            for vec in vectors:
                formatted_vectors.append({
                    "id": vec["id"],
                    "values": vec["values"],
                    "metadata": vec.get("metadata", {})
                })
            
            self.index.upsert(vectors=formatted_vectors, namespace=namespace)
        except Exception as e:
            raise Exception(f"Failed to upsert vectors: {str(e)}")
    
    def query(self, vector: List[float], top_k: int = 5, namespace: Optional[str] = None) -> List[Dict]:
        """Query Pinecone for similar vectors"""
        try:
            results = self.index.query(
                vector=vector,
                top_k=top_k,
                include_metadata=True,
                namespace=namespace
            )
            
            return [
                {
                    "id": match["id"],
                    "score": match["score"],
                    "metadata": match.get("metadata", {})
                }
                for match in results.get("matches", [])
            ]
        except Exception as e:
            raise Exception(f"Failed to query vectors: {str(e)}")
    
    def delete(self, ids: List[str], namespace: Optional[str] = None):
        """Delete vectors from Pinecone"""
        try:
            self.index.delete(ids=ids, namespace=namespace)
        except Exception as e:
            raise Exception(f"Failed to delete vectors: {str(e)}")

class WeaviateVectorStore(VectorStore):
    """
    Weaviate vector database implementation
    """
    
    def __init__(self, url: str, api_key: Optional[str] = None):
        """
        Initialize Weaviate client
        
        Args:
            url: Weaviate instance URL
            api_key: Optional API key for authentication
        """
        try:
            import weaviate
            auth_config = weaviate.AuthApiKey(api_key=api_key) if api_key else None
            self.client = weaviate.Client(url=url, auth_client_secret=auth_config)
        except ImportError:
            raise ImportError("weaviate-client not installed. Install it with: pip install weaviate-client")
        except Exception as e:
            raise Exception(f"Failed to initialize Weaviate: {str(e)}")
    
    def upsert(self, vectors: List[Dict], namespace: Optional[str] = None):
        """Upsert vectors to Weaviate"""
        try:
            class_name = namespace or "Document"
            
            with self.client.batch as batch:
                for vec in vectors:
                    properties = vec.get("metadata", {})
                    properties["content"] = vec.get("metadata", {}).get("content", "")
                    
                    self.client.data_object.create(
                        data_object=properties,
                        class_name=class_name,
                        vector=vec["values"]
                    )
        except Exception as e:
            raise Exception(f"Failed to upsert vectors: {str(e)}")
    
    def query(self, vector: List[float], top_k: int = 5, namespace: Optional[str] = None) -> List[Dict]:
        """Query Weaviate for similar vectors"""
        try:
            class_name = namespace or "Document"
            
            result = self.client.query.get(
                class_name,
                ["content", "metadata"]
            ).with_near_vector({
                "vector": vector
            }).with_limit(top_k).do()
            
            results = []
            if "data" in result and "Get" in result["data"]:
                for item in result["data"]["Get"].get(class_name, []):
                    results.append({
                        "id": item.get("_additional", {}).get("id"),
                        "score": item.get("_additional", {}).get("certainty", 0),
                        "metadata": {k: v for k, v in item.items() if k != "_additional"}
                    })
            
            return results
        except Exception as e:
            raise Exception(f"Failed to query vectors: {str(e)}")
    
    def delete(self, ids: List[str], namespace: Optional[str] = None):
        """Delete vectors from Weaviate"""
        try:
            class_name = namespace or "Document"
            for vec_id in ids:
                self.client.data_object.delete(uuid=vec_id, class_name=class_name)
        except Exception as e:
            raise Exception(f"Failed to delete vectors: {str(e)}")

