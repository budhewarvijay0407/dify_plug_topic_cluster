## table\_analyser

**Author:** vijaybudhewar
**Version:** 0.0.1
**Type:** tool

### Description



\# Table Analyser Tool



A Dify plugin CSV or Excel files and performs topic clustering on specified text columns using TF-IDF embedding and K-means clustering to identify topic groups in the data



\## Features



\- \*\*File Support\*\*: CSV, Excel (.xlsx, .xls) files

\- \*\*Basic Analysis\*\*: Column names, row counts, data types

\- \*\*Topic Clustering\*\*: Advanced text clustering using TF-IDF embeddings and K-means clustering

\- \*\*Data Validation\*\*: Automatic data type checking and text length validation

\- \*\*Flexible Configuration\*\*: Configurable embedding models and clustering methods



\## Installation



1\. Install the required dependencies:

```bash

pip install -r requirements.txt

```



2\. \*\*No additional setup required\*\* - The tool uses TF-IDF vectorization by default



3\. Ensure the tool files are in your Dify plugin directory:

&nbsp;  - `table\_analyser.py` - Main tool implementation

&nbsp;  - `table\_analyser.yaml` - Tool configuration

&nbsp;  - `requirements.txt` - Python dependencies



\## Usage



\### Basic Parameters



\- \*\*query\*\* (required): Analysis request or query string

\- \*\*operation\*\* (required): Type of operation to perform

&nbsp; - Currently supported: `topic\_clustering`

\- \*\*clustering\_col\*\* (required for topic\_clustering): Column name to cluster on

\- \*\*embedding\_model\*\* (optional): Embedding model to use (default: "tfidf")

\- \*\*clustering\_method\*\* (optional): Clustering method (default: "kmeans")



\### Topic Clustering Example



```python

\# Example tool parameters

tool\_parameters = {

&nbsp;   "query": "Analyze customer feedback and find common themes",

&nbsp;   "operation": "topic\_clustering",

&nbsp;   "clustering\_col": "feedback\_text",

&nbsp;   "embedding\_model": "tfidf",

&nbsp;   "clustering\_method": "kmeans"

}

```



\### Data Requirements



The tool automatically validates your data:



1\. \*\*Column Existence\*\*: The specified clustering column must exist in the dataset

2\. \*\*Data Type\*\*: The clustering column must be of string/varchar datatype

3\. \*\*Text Length\*\*: Each text value must have at least 10 characters

4\. \*\*Data Quality\*\*: Rows with NaN values in the clustering column are automatically removed



\### Clustering Process



1\. \*\*Text Preprocessing\*\*: 

&nbsp;  - Converts text to lowercase

&nbsp;  - Removes stop words

&nbsp;  - Creates n-gram features (1-2 words)



2\. \*\*Embedding Creation\*\*:

&nbsp;  - \*\*TF-IDF\*\*: Traditional text vectorization with 1000 max features, stop word removal, and n-gram features (1-2 words)



3\. \*\*Clustering\*\*:

&nbsp;  - Automatically determines optimal number of clusters

&nbsp;  - Ensures at least 5 samples per cluster

&nbsp;  - Maximum 10 clusters



4\. \*\*Results\*\*:

&nbsp;  - Cluster sizes and characteristics

&nbsp;  - Top features for each cluster

&nbsp;  - Sample texts from each cluster



\## Output Format



The tool provides a structured dictionary output with cluster information:



```python

{

&nbsp;   "status": "success",

&nbsp;   "dataset\_info": {

&nbsp;       "total\_rows": 1000,

&nbsp;       "cleaned\_rows": 950,

&nbsp;       "clustered\_column": "feedback\_text",

&nbsp;       "embedding\_model": "tfidf",

&nbsp;       "clustering\_method": "kmeans"

&nbsp;   },

&nbsp;   "clusters": {

&nbsp;       "1": {

&nbsp;           "values": \[

&nbsp;               "The customer service team was very helpful and responsive...",

&nbsp;               "Response time was excellent, staff was knowledgeable...",

&nbsp;               "Very helpful staff, quick resolution to my issue..."

&nbsp;           ],

&nbsp;           "size": 245,

&nbsp;           "top\_features": \["customer", "service", "helpful", "response", "time"]

&nbsp;       },

&nbsp;       "2": {

&nbsp;           "values": \[

&nbsp;               "Product quality exceeded expectations, very satisfied...",

&nbsp;               "Fast delivery and good packaging, item arrived intact...",

&nbsp;               "Shipping was quick and reliable, no issues..."

&nbsp;           ],

&nbsp;           "size": 198,

&nbsp;           "top\_features": \["product", "quality", "delivery", "shipping", "fast"]

&nbsp;       }

&nbsp;   }

}

```



\### Dictionary Structure



\- \*\*status\*\*: Success/error status of the operation

\- \*\*dataset\_info\*\*: Information about the dataset and processing parameters

\- \*\*clusters\*\*: Dictionary where keys are cluster names ("1", "2", "3", etc.) and values contain:

&nbsp; - \*\*values\*\*: List of actual text values from the clustered column assigned to that cluster

&nbsp; - \*\*size\*\*: Number of items in the cluster

&nbsp; - \*\*top\_features\*\*: Top 5 most important features for the cluster



\## Error Handling



The tool provides clear error messages for common issues:



\- \*\*File Format\*\*: Only CSV and Excel files supported

\- \*\*Column Missing\*\*: Specified column not found in dataset

\- \*\*Data Type\*\*: Column must be string/varchar type

\- \*\*Text Length\*\*: No rows meet minimum 10-character requirement

\- \*\*Empty Data\*\*: No valid data after cleaning



\## Dependencies



\- `pandas` >= 1.5.0 - Data manipulation

\- `numpy` >= 1.21.0 - Numerical operations

\- `scikit-learn` >= 1.1.0 - Machine learning algorithms

\- `openpyxl` >= 3.0.0 - Excel file support

\- `xlrd` >= 2.0.0 - Legacy Excel file support



\## Extensibility



The tool is designed to be easily extensible:



\- Add new embedding models in the `\_perform\_topic\_clustering` method

\- Implement additional clustering algorithms

\- Add new analysis operations

\- Customize text preprocessing steps



\## License



This tool is part of the Dify plugin ecosystem. 

