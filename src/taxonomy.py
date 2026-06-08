"""Taxonomy data for candidate ranking — title tiers, company lists, skill categories."""

ML_TITLES = {
    "ml engineer", "machine learning engineer", "ai engineer", "ai research engineer",
    "senior ml engineer", "senior machine learning engineer", "senior ai engineer",
    "applied scientist", "research engineer", "nlp engineer",
    "junior ml engineer", "junior machine learning engineer",
}

ENG_ML_TITLES = {
    "data scientist", "data engineer", "senior data engineer", "senior data scientist",
    "analytics engineer", "senior analytics engineer",
}

SOFTWARE_TITLES = {
    "software engineer", "senior software engineer", "full stack developer",
    "backend engineer", "frontend engineer", "cloud engineer", "devops engineer",
    "senior devops engineer", "senior cloud engineer",
    "java developer", "senior java developer", ".net developer", "mobile developer",
    "qa engineer", "data analyst",
}

NON_TECH_TITLES = {
    "business analyst", "project manager", "operations manager", "marketing manager",
    "hr manager", "accountant", "content writer", "sales executive",
    "customer support", "graphic designer", "civil engineer", "mechanical engineer",
}

CONSULTING_FIRMS = {
    "tcs", "infosys", "wipro", "accenture", "cognizant", "capgemini",
    "tech mahindra", "mindtree", "l&t infotech", "ltimindtree", "hcl",
    "hcl technologies", "hexaware", "mphasis", "persistent systems",
    "virtusa", "syntel", "igate", "patni",
}

PRODUCT_COMPANIES = {
    "google", "meta", "microsoft", "amazon", "apple", "netflix",
    "uber", "lyft", "airbnb", "twitter", "linkedin", "salesforce",
    "oracle", "adobe", "intuit", "paypal", "stripe", "square",
    "shopify", "spotify", "slack", "zoom", "datadog", "databricks",
    "snowflake", "confluent", "elastic", "mongodb", "redis",
    "vercel", "netlify", "github", "gitlab", "docker", "hashicorp",
    "openai", "anthropic", "cohere", "hugging face", "replicate",
    "scale ai", "labelbox", "snorkel ai", "weaviate", "pinecone",
    "zomato", "swiggy", "ola", "uber india", "razorpay", "phonepe",
    "byju's", "flipkart", "myntra", "paytm", "makemytrip",
    "redrob", "redrob ai",
}

CORE_AI_SKILLS = {
    "python", "pytorch", "tensorflow", "keras", "scikit-learn", "sklearn",
    "xgboost", "lightgbm", "catboost", "jax", "numpy", "pandas",
}

NLP_SKILLS = {
    "nlp", "natural language processing", "llm", "large language model",
    "transformers", "hugging face", "huggingface transformers",
    "bert", "gpt", "gpt-2", "gpt-3", "gpt-4", "llama", "mistral",
    "fine-tuning", "fine tuning", "peft", "lora", "qlora",
    "rlagents", "rlhf", "dpo", "prompt engineering",
    "langchain", "llamaindex", "haystack",
    "rag", "retrieval augmented generation",
    "tokenization", "tokenizer", "spacy", "nltk", "stanford nlp",
    "text classification", "sentiment analysis", "ner",
    "named entity recognition", "text generation", "summarization",
    "machine translation", "seq2seq", "attention",
}

RETRIEVAL_SKILLS = {
    "embeddings", "embedding", "sentence-transformers", "sentence transformers",
    "bge", "e5", "text-embedding", "openai embeddings",
    "vector search", "vector database", "vector db",
    "pinecone", "weaviate", "qdrant", "milvus", "faiss",
    "opensearch", "elasticsearch", "hybrid search",
    "bm25", "tf-idf", "information retrieval", "ir",
    "reranking", "re-ranking", "ranking", "learning to rank",
    "ndcg", "mrr", "map", "mean average precision",
    "recommendation system", "recommender system", "recommendation",
    "collaborative filtering", "content-based filtering",
}

MLOPS_SKILLS = {
    "mlops", "mlflow", "kubeflow", "airflow",
    "docker", "kubernetes", "terraform", "ci/cd",
    "model deployment", "model serving", "model monitoring",
    "torchserve", "tensorflow serving", "bentoml", "triton",
    "feature store", "feast", "tecton",
}

CV_SKILLS = {
    "computer vision", "cv", "opencv", "yolo", "detection",
    "object detection", "image classification", "image segmentation",
    "cnn", "convolutional neural network", "resnet", "efficientnet",
    "gan", "generative adversarial network", "stable diffusion",
    "diffusion", "vit", "vision transformer",
}

ALL_AI_SKILLS = CORE_AI_SKILLS | NLP_SKILLS | RETRIEVAL_SKILLS | MLOPS_SKILLS | CV_SKILLS
HIGH_VALUE_SKILLS = CORE_AI_SKILLS | NLP_SKILLS | RETRIEVAL_SKILLS

INDIA_METROS = {"hyderabad", "mumbai", "delhi", "bangalore", "bengaluru", "gurgaon", "chennai", "kolkata", "ahmedabad"}
INDIA_PREFERRED_CITIES = {"pune", "noida"} | INDIA_METROS

RELEVANT_FIELDS = {
    "computer science", "computer engineering", "data science",
    "artificial intelligence", "machine learning", "information technology",
    "mathematics", "statistics", "electronics", "electrical engineering",
}

TOP_INSTITUTIONS = {"iit", "iisc", "nit", "iiit", "bits", "bits pilani"}

DESCRIPTION_KEYWORDS = [
    "machine learning", "deep learning", "nlp", "recommendation",
    "ranking", "search", "retrieval", "embedding", "llm",
    "pipeline", "model", "deployment", "a/b test", "ab test",
    "fine-tuning", "fine tuning", "production",
]
