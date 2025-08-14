from collections.abc import Generator
from typing import Any
import pandas as pd
import io
import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

class TableAnalyserTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:

        """
        Analyze CSV data and perform topic clustering on specified columns.

        Args:
            tool_parameters: A dictionary containing the tool input parameters:
                - file (str) : The name of uploaded file (csv/excel)
                - operation (str) : The operation to perform (e.g., 'topic_clustering')
                - embedding_model (str) : The embedding model for creating clusters
                - clustering_method (str) : The method of clustering  
                - clustering_col (str) : The column to cluster on
                

        Yields:
            ToolInvokeMessage: A message containing the analysis results.

        Raises:
            Exception: If analysis fails, an exception with error information is thrown.
        """

        file = tool_parameters.get("file")
        if file.extension not in [".csv", ".xlsx", ".xls"]:
            raise ValueError("Only CSV and Excel files are supported.")
        
        operation = tool_parameters.get("operation","topic_clustering")
        clustering_method = tool_parameters.get("clustering_method", "kmeans")
        clustering_col = tool_parameters.get("clustering_col")

        try:
            # Read the file based on extension
            if file.extension == ".csv":
                df = pd.read_csv(io.BytesIO(file.blob))
            else:
                df = pd.read_excel(io.BytesIO(file.blob))

            numer_rows = len(df)
            columns = df.columns.tolist()

            if operation == 'topic_clustering':
                if not clustering_col:
                    raise ValueError("clustering_col parameter is required for topic clustering")
                
                if clustering_col not in columns:
                    raise ValueError(f"Column '{clustering_col}' not found in the dataset. Available columns: {columns}")
                
                # Check if the clustering column has string/varchar datatype
                if not pd.api.types.is_string_dtype(df[clustering_col]):
                    raise ValueError(f"Column '{clustering_col}' must be of string/varchar datatype. Current dtype: {df[clustering_col].dtype}")
                
                # Remove rows where the clustering column has NaN values
                df_clean = df.dropna(subset=[clustering_col])
                
                # Check minimum character length requirement (at least 10 characters)
                df_clean = df_clean[df_clean[clustering_col].str.len() >= 10]
                
                if len(df_clean) == 0:
                    raise ValueError(f"No rows found in column '{clustering_col}' with at least 10 characters after cleaning")
                
                # Perform topic clustering
                clustering_results = self._perform_topic_clustering(
                    df_clean, 
                    clustering_col, 
                    clustering_method
                )
                
                # Prepare results
                result_message = f"Topic clustering completed successfully!\n\n"
                result_message += f"Dataset: {numer_rows} total rows, {len(df_clean)} rows after cleaning\n"
                result_message += f"Clustered column: {clustering_col}\n"
                result_message += f"Clustering method: {clustering_method}\n\n"
                result_message += f"Clustering Results:\n{clustering_results}"
                
                # Create the final output dictionary
                output_dict = {
                    "status": "success",
                    "dataset_info": {
                        "total_rows": numer_rows,
                        "cleaned_rows": len(df_clean),
                        "clustered_column": clustering_col,
                        "clustering_method": clustering_method
                    },
                    "clusters": clustering_results
                }
                
                yield self.create_json_message(output_dict)
            
            else:
                yield self.create_text_message(f"Operation '{operation}' not implemented yet. Available operations: topic_clustering")

        except Exception as e:
            error_message = f"Error during analysis: {str(e)}"
            yield self.create_text_message(error_message)

    def _perform_topic_clustering(self, df, clustering_col, clustering_method):
        """
        Perform topic clustering on the specified column.
        
        Args:
            df: Cleaned DataFrame
            clustering_col: Column to cluster on
            clustering_method: Clustering method to use
            
        Returns:
            dict: Dictionary with cluster names as keys and column values as values
        """
        try:
            # Prepare text data
            text_data = df[clustering_col].astype(str).tolist()
            
            # Use TF-IDF vectorization for text clustering
            vectorizer = TfidfVectorizer(
                max_features=1000,
                stop_words='english',
                ngram_range=(1, 2),
                min_df=2
            )
            embeddings = vectorizer.fit_transform(text_data)
            feature_names = vectorizer.get_feature_names_out()
            
            # Perform clustering
            if clustering_method.lower() == "kmeans":
                # Determine optimal number of clusters using elbow method
                n_clusters = min(10, len(text_data) // 5)  # At least 5 samples per cluster
                if n_clusters < 2:
                    n_clusters = 2
                
                kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
                cluster_labels = kmeans.fit_predict(embeddings)
                
                # Get cluster centers and top features
                cluster_centers = kmeans.cluster_centers_
                
                # Create clusters dictionary
                clusters_dict = {}
                for i in range(n_clusters):
                    cluster_mask = cluster_labels == i
                    cluster_size = cluster_mask.sum()
                    cluster_texts = [text_data[j] for j, mask in enumerate(cluster_mask) if mask]
                    
                    # Get top features for this cluster
                    if len(feature_names) > 0:
                        top_features_idx = cluster_centers[i].argsort()[-10:][::-1]
                        top_features = [feature_names[idx] for idx in top_features_idx if idx < len(feature_names)]
                        top_features = top_features[:5]  # Keep top 5 features
                    else:
                        top_features = []
                    
                    # Store cluster data
                    clusters_dict[str(i+1)] = {
                        "values": cluster_texts,  # The actual column values assigned to this cluster
                        "size": int(cluster_size),
                        "top_features": top_features
                    }
                
                results = clusters_dict
                
            else:
                # Default to K-means if method not recognized
                results = self._perform_topic_clustering(df, clustering_col, "kmeans")
            
            return  results
            
        except Exception as e:
            return {"error": f"Error during clustering: {str(e)}"}




