# Financial RAG System

A Mini Retrieval-Augmented Generation (RAG) system for financial data that combines textual knowledge (FAQs) and quantitative data (fund performance metrics) to answer financial questions.

## Overview

This system implements a comprehensive RAG pipeline that can:
- Process both textual FAQs and numerical fund performance data
- Perform semantic search using FAISS and OpenAI embeddings
- Perform lexical search using BM25 and TF-IDF
- Combine both approaches in hybrid search
- Generate answers using OpenAI's GPT models
- Cache embeddings for improved performance

## Architecture

### Components

1. **Data Processor** (`data_processor.py`)
   - Loads and processes CSV data (FAQs and fund performance)
   - Creates embeddings using OpenAI's text-embedding-ada-002 model
   - Converts numerical fund data into text descriptions

2. **Search Engine** (`search_engine.py`)
   - Implements multiple search methods:
     - Semantic search using FAISS
     - Lexical search using BM25
     - Lexical search using TF-IDF
     - Hybrid search combining semantic and lexical approaches
   - Supports caching and persistence of indices

3. **LLM Service** (`llm_service.py`)
   - Handles OpenAI API interactions
   - Generates embeddings for queries
   - Creates contextual responses using retrieved documents

4. **FastAPI Application** (`main.py`)
   - RESTful API endpoints for querying the system
   - Support for different retrieval modes
   - Health checks and system statistics

## Features

### Retrieval Modes

1. **Semantic Search**
   - Uses FAISS for vector similarity search
   - Leverages OpenAI embeddings for query understanding
   - Best for conceptual and contextual queries

2. **Lexical Search**
   - BM25 implementation for keyword-based search
   - TF-IDF alternative for term frequency analysis
   - Best for exact keyword matches

3. **Hybrid Search**
   - Combines semantic and lexical approaches
   - Configurable weighting (alpha parameter)
   - Provides balanced results for diverse query types

### Data Processing

- **FAQs**: Direct text processing with Q&A format
- **Fund Data**: Converted to descriptive text including:
  - Fund name and category
  - Performance metrics (CAGR, volatility, Sharpe ratio)
  - Natural language descriptions

## Installation

### Prerequisites

- Python 3.8+ (for local development)
- Docker and Docker Compose (for containerized deployment)
- OpenAI API key

### Option 1: Docker Deployment (Recommended)

1. **Clone/Download the project**
   ```bash
   # Ensure you have the following files:
   # - faqs.csv
   # - funds.csv
   # - All Python files
   # - Dockerfile
   # - docker-compose.yml
   ```

2. **Set up environment variables**
   ```bash
   # Create a .env file with your OpenAI API key
   echo "OPENAI_API_KEY=your_api_key_here" > .env
   ```

3. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

4. **Access the API**
   - API: `http://localhost:8000`
   - Documentation: `http://localhost:8000/docs`

### Option 2: Local Development

1. **Clone/Download the project**
   ```bash
   # Ensure you have the following files:
   # - faqs.csv
   # - funds.csv
   # - All Python files
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   # Create a .env file with your OpenAI API key
   echo "OPENAI_API_KEY=your_api_key_here" > .env
   ```

4. **Initialize the system**
   ```bash
   python init_system.py
   ```

5. **Start the server**
   ```bash
   python main.py
   ```

## Docker Deployment

### Quick Start with Docker

1. **Build and run the container**
   ```bash
   docker-compose up --build
   ```

2. **Access the API**
   - API: `http://localhost:8000`
   - Documentation: `http://localhost:8000/docs`

### Docker Commands

```bash
# Build the image
docker build -t financial-rag-api .

# Run the container
docker run -p 8000:8000 --env-file .env financial-rag-api

# Run with Docker Compose
docker-compose up --build

# Stop the services
docker-compose down

# View logs
docker-compose logs -f
```

### Environment Variables

Create a `.env` file with the following variables:

```bash
OPENAI_API_KEY=your_openai_api_key_here
HOST=0.0.0.0
PORT=8000
```

## Usage

### API Endpoints

#### Main Query Endpoint
```bash
POST /query
{
    "query": "Which funds have the best Sharpe ratio?",
    "retrieval_mode": "hybrid",
    "k": 5
}
```

#### Direct Search Endpoints
```bash
# Semantic search
GET /search/semantic?query=best performing funds&k=5

# Lexical search
GET /search/lexical?query=Sharpe ratio&k=5

# Hybrid search
GET /search/hybrid?query=balanced funds&k=5&alpha=0.7
```

#### System Information
```bash
# Health check
GET /health

# System statistics
GET /stats
```

### Example Queries

1. **FAQ Questions**
   - "What is a mutual fund?"
   - "What is CAGR?"
   - "What is the Sharpe ratio?"

2. **Fund Performance Questions**
   - "Which funds have the best Sharpe ratio?"
   - "Show me large cap equity funds"
   - "What are the top performing balanced funds?"

3. **Comparative Analysis**
   - "Compare Axis Bluechip Fund with HDFC Top 100 Fund"
   - "Which small cap funds have the highest returns?"

## Design Decisions and Trade-offs

### Architecture Choices

1. **FAISS for Vector Search**
   - **Pros**: Fast similarity search, supports large datasets, memory efficient
   - **Cons**: Requires pre-computed embeddings, less flexible than some alternatives
   - **Trade-off**: Chose performance over flexibility

2. **OpenAI Embeddings**
   - **Pros**: High quality semantic understanding, consistent with LLM model
   - **Cons**: API costs, rate limits, external dependency
   - **Trade-off**: Chose quality over cost control

3. **Hybrid Search Implementation**
   - **Pros**: Combines strengths of both approaches, configurable weighting
   - **Cons**: More complex, requires tuning alpha parameter
   - **Trade-off**: Chose effectiveness over simplicity

### Data Processing Decisions

1. **Text Conversion of Numerical Data**
   - **Rationale**: Enables semantic search on numerical metrics
   - **Trade-off**: Some loss of numerical precision for better searchability

2. **Embedding Caching**
   - **Pros**: Faster startup, reduced API calls
   - **Cons**: Storage overhead, potential staleness
   - **Trade-off**: Chose performance over storage efficiency

### Performance Considerations

1. **Batch Processing**
   - Embeddings created in batches to handle rate limits
   - Error handling with fallback vectors

2. **Index Persistence**
   - FAISS indices saved to disk for faster startup
   - Pickle serialization for other components

3. **Memory Management**
   - Efficient numpy arrays for embeddings
   - Lazy loading of large datasets

## Assumptions

1. **Data Quality**: Assumes clean, well-formatted CSV data
2. **API Availability**: Relies on OpenAI API being available
3. **Memory**: Assumes sufficient RAM for embedding storage
4. **Network**: Requires internet connection for OpenAI API calls
5. **Query Language**: Optimized for English queries

## Testing

Run the test suite:
```bash
python test_system.py
```

This will test:
- Health endpoints
- System statistics
- Various query types
- Different retrieval modes
- Direct search functionality

## Performance Metrics

The system provides statistics via `/stats` endpoint:
- Total documents processed
- FAQ vs Fund document counts
- Embedding dimensions
- FAISS index size

## Future Improvements

1. **Advanced Hybrid Search**
   - Dynamic alpha parameter based on query type
   - Query classification for optimal retrieval mode

2. **Enhanced Caching**
   - Query result caching
   - Embedding versioning

3. **Better Error Handling**
   - Graceful degradation when APIs are unavailable
   - Retry mechanisms for failed requests

4. **Monitoring**
   - Query performance metrics
   - API usage tracking
   - Response quality assessment

## Troubleshooting

### Common Issues

1. **OpenAI API Key Not Set**
   - Ensure `.env` file exists with valid API key
   - Check environment variable loading

2. **Memory Issues**
   - Reduce batch size in data processing
   - Consider using FAISS with GPU support

3. **Slow Startup**
   - Check if indices are being rebuilt unnecessarily
   - Verify cached files exist in `indices/` directory

4. **Poor Search Results**
   - Try different retrieval modes
   - Adjust hybrid search alpha parameter
   - Check query formulation

## License

This project is part of the Qonfido Founding Engineer Assessment.
