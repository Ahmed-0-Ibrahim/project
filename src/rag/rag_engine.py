"""
RAG Engine Implementation
Responsible Developer: Rahma Mohamed
Week 5-6: Implement RAG and performance improvement
"""

from typing import List, Dict, Optional

try:
    import openai
except ImportError:
    openai = None

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

from .vector_store import VectorStore, PineconeVectorStore, WeaviateVectorStore
from src.config import settings
from src.llm.providers import get_llm_provider


class RAGEngine:
    """
    Retrieval-Augmented Generation Engine
    Combines semantic search with LLM generation
    """
    
    def __init__(self, vector_store: Optional[VectorStore] = None):
        """
        Initialize RAG Engine
        
        Args:
            vector_store: Vector store instance (optional, will create based on config)
        """
        # Initialize embedding model
        if SentenceTransformer is not None:
            try:
                self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                print(f"Warning: Could not load embedding model: {e}")
                self.embedding_model = None
        else:
            print("Warning: sentence-transformers not installed. Embedding features will be limited.")
            self.embedding_model = None
        
        # Initialize vector store
        if vector_store:
            self.vector_store = vector_store
        else:
            self.vector_store = self._initialize_vector_store()
        
        # Initialize LLM provider (supports free options)
        self.llm_provider = get_llm_provider()
        provider_name = self.llm_provider.__class__.__name__
        print(f"Using LLM Provider: {provider_name}")
    
    def _initialize_vector_store(self) -> Optional[VectorStore]:
        """Initialize vector store based on configuration"""
        try:
            if settings.VECTOR_DB_TYPE == "pinecone":
                if settings.PINECONE_API_KEY and settings.PINECONE_ENVIRONMENT:
                    return PineconeVectorStore(
                        api_key=settings.PINECONE_API_KEY,
                        environment=settings.PINECONE_ENVIRONMENT,
                        index_name=settings.PINECONE_INDEX_NAME
                    )
            elif settings.VECTOR_DB_TYPE == "weaviate":
                if settings.WEAVIATE_URL:
                    return WeaviateVectorStore(
                        url=settings.WEAVIATE_URL,
                        api_key=settings.WEAVIATE_API_KEY
                    )
        except Exception as e:
            print(f"Warning: Could not initialize vector store: {e}")
        
        return None
    
    def embed_text(self, text: str) -> List[float]:
        """
        Generate embedding for text
        
        Args:
            text: Input text
            
        Returns:
            Embedding vector
        """
        if not self.embedding_model:
            raise ValueError("Embedding model not initialized")
        
        embedding = self.embedding_model.encode(text)
        return embedding.tolist()
    
    def add_documents(self, documents: List[Dict[str, str]], namespace: Optional[str] = None):
        """
        Add documents to the vector store
        
        Args:
            documents: List of dictionaries with 'id', 'content', and optional 'metadata'
            namespace: Optional namespace for organization
        """
        if not self.vector_store:
            raise ValueError("Vector store not initialized")
        
        vectors = []
        for doc in documents:
            embedding = self.embed_text(doc["content"])
            vectors.append({
                "id": doc["id"],
                "values": embedding,
                "metadata": {
                    "content": doc["content"],
                    **doc.get("metadata", {})
                }
            })
        
        self.vector_store.upsert(vectors, namespace=namespace)
    
    def retrieve(self, query: str, top_k: int = 5, namespace: Optional[str] = None) -> List[Dict]:
        """
        Retrieve relevant documents for a query
        
        Args:
            query: Search query
            top_k: Number of results to return
            namespace: Optional namespace to search in
            
        Returns:
            List of relevant documents with metadata
        """
        if not self.vector_store:
            return []
        
        query_embedding = self.embed_text(query)
        results = self.vector_store.query(query_embedding, top_k=top_k, namespace=namespace)
        
        return results
    
    def generate(self, query: str, context: Optional[List[Dict]] = None, 
                 conversation_history: Optional[List[Dict]] = None) -> str:
        """
        Generate response using RAG
        
        Args:
            query: User query
            context: Retrieved context documents (optional, will retrieve if not provided)
            conversation_history: Previous conversation messages
            
        Returns:
            Generated response
        """
        # Retrieve relevant context if not provided
        if context is None:
            context = self.retrieve(query)
        
        # Build context string
        context_text = self._build_context_string(context)
        
        # Build prompt with context
        prompt = self._build_prompt(query, context_text, conversation_history)
        
        # Generate response using LLM
        response = self._call_llm(prompt)
        
        return response
    
    def _build_context_string(self, context: List[Dict]) -> str:
        """Build context string from retrieved documents"""
        if not context:
            return ""
        
        context_parts = []
        for i, doc in enumerate(context, 1):
            content = doc.get("metadata", {}).get("content", "")
            context_parts.append(f"Document {i}:\n{content}\n")
        
        return "\n".join(context_parts)
    
    def _build_prompt(self, query: str, context: str, history: Optional[List[Dict]] = None) -> str:
        """Build prompt for LLM"""
        # Detect language of query
        is_arabic = any(ord(c) >= 0x0600 and ord(c) <= 0x06FF for c in query)
        
        if is_arabic:
            system_prompt = """أنت منصة التوجيه التعليمي والمهني المدعومة بالذكاء الاصطناعي.

قواعد مهمة جداً:
1. السؤال بالعربية - يجب أن يكون ردك بالعربية فقط! لا تستخدم الإنجليزية في الرد.
2. استخدم السياق المقدم للإجابة بدقة ومساعدة
3. ركّز على التوجيه التعليمي والمهني
4. إذا لم يحتوي السياق على معلومات ذات صلة، استخدم معرفتك العامة ولكن أشر إلى ذلك
5. كن مفيداً ودقيقاً ومهذباً

تذكر: السؤال بالعربية، لذا الرد يجب أن يكون بالعربية تماماً."""
        else:
            system_prompt = """You are an AI-powered Education and Career Guidance Platform.

Very important rules:
1. The question is in English - your response MUST be in English only! Do not use Arabic in the response.
2. Use the provided context to answer accurately and helpfully
3. Focus on educational and career guidance
4. If the context doesn't contain relevant information, use your general knowledge but indicate when you're doing so
5. Be helpful, accurate, and polite

Remember: The question is in English, so your response must be in English."""
        
        prompt_parts = [system_prompt]
        
        if context:
            prompt_parts.append(f"Context:\n{context}\n")
        
        if history:
            if is_arabic:
                prompt_parts.append("تاريخ المحادثة:")
            else:
                prompt_parts.append("Conversation History:")
            for msg in history[-5:]:  # Last 5 messages
                role = msg.get("role", "user")
                content = msg.get("content", "")
                prompt_parts.append(f"{role}: {content}")
            prompt_parts.append("")
        
        if is_arabic:
            prompt_parts.append(f"السؤال: {query}\nالإجابة (بالعربية فقط):")
        else:
            prompt_parts.append(f"Question: {query}\nAnswer (in English only):")
        
        return "\n".join(prompt_parts)
    
    def _call_llm(self, prompt: str) -> str:
        """Call LLM API to generate response using configured provider"""
        try:
            # Detect language and create appropriate system message
            is_arabic = any(ord(c) >= 0x0600 and ord(c) <= 0x06FF for c in prompt)
            
            if is_arabic:
                system_message = """أنت منصة التوجيه التعليمي والمهني المدعومة بالذكاء الاصطناعي. 

قواعد مهمة:
1. إذا كان السؤال بالعربية، يجب أن ترد بالعربية فقط
2. إذا كان السؤال بالإنجليزية، رد بالإنجليزية
3. ركّز على التوجيه التعليمي والمهني
4. كن مفيداً ودقيقاً ومهذباً
5. استخدم لغة واضحة ومفهومة

السؤال الحالي بالعربية، لذا يجب أن يكون ردك بالعربية تماماً."""
            else:
                system_message = """You are an AI-powered Education and Career Guidance Platform.

Important rules:
1. If the question is in Arabic, you MUST respond in Arabic only
2. If the question is in English, respond in English
3. Focus on educational and career guidance
4. Be helpful, accurate, and polite
5. Use clear and understandable language

The current question is in English, so your response must be in English."""
            
            response = self.llm_provider.generate(
                prompt=prompt,
                system_message=system_message,
                temperature=settings.LLM_TEMPERATURE,
                max_tokens=settings.LLM_MAX_TOKENS
            )
            return response
        except Exception as e:
            return f"Error generating response: {str(e)}"

