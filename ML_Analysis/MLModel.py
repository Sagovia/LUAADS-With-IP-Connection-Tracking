import sys
print("PATH BELOW:")
print(sys.path)

from ML_Analysis.VectorizationStrategies import VectorizationStrategies
import pandas
from Log_Parsing_Module.ParsedLog import ParsedLog
from Log_Parsing_Module.LogParserManager import LogParserManager
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import IsolationForest
import numpy as np

class MLModel:
    def __init__(self, parsedData:list[ParsedLog], contamination):
        VectorizationStrategyObj = VectorizationStrategies(parsedData)
        self.MLStrategySelector = {"syslog" : VectorizationStrategyObj.vectorizeDataSysLog,
                                    "authlog" : VectorizationStrategyObj.vectorizeDataAuthLog
                                    }
        
        self.model = IsolationForest(
            contamination = contamination,
            random_state=42,
            n_estimators=100,
            max_samples='auto',
            bootstrap=False
        )
        self.vectorizeData = None
        self.prediction = None

    # Vectorize data will proceed relative to log type.
    def vectorizeData(self, logFile:str):
        self.vectorizeData = self.MLStrategySelector[logFile]

    # Train unsupervised anomaly model.
    def trainData(self):
        """
        Train the Isolation Forest model
        """
        if self.vectorizedData is None:
            raise Exception("Data not vectorized. Call vectorizeData() first.")
        
        print("Training Isolation Forest model...")
        
        # Convert sparse matrix to dense for Isolation Forest
        X = self.vectorizedData.toarray()
        
        # Fit the model
        self.model.fit(X)
        
        print("Model trained successfully")
        print(f"Number of estimators: {self.model.n_estimators}")
        
        return self.model

    # Predict anomalies.
    def prediction(self):
        """
        Predict anomalies using trained model
        
        Returns:
            predictions: Array where -1 = anomaly, 1 = normal
        """
        if self.model is None:
            raise Exception("Model not trained. Call train() first.")
        
        if self.vectorizedData is None:
            raise Exception("Data not vectorized. Call vectorizeData() first.")
        
        # Convert to dense array
        X = self.vectorizedData.toarray()
        
        # Predict (-1 for anomalies, 1 for normal)
        self.predictions = self.model.predict(X)
        
        # Get anomaly scores (lower = more anomalous)
        self.anomaly_scores = self.model.score_samples(X)
        
        num_anomalies = np.sum(self.predictions == -1)
        num_normal = np.sum(self.predictions == 1)
        
        print(f"\nPrediction Summary:")
        print(f"  Normal logs: {num_normal}")
        print(f"  Anomalous logs: {num_anomalies}")
        print(f"  Anomaly rate: {num_anomalies / len(self.predictions) * 100:.2f}%")
        
        return self.predictions
    
    def getAnomalyScores(self):
        """
        Get anomaly scores for all samples
        Lower scores = more anomalous
        
        Returns:
            Array of anomaly scores
        """
        if self.anomaly_scores is None:
            self.predict()
        
        return self.anomaly_scores
    
    def getAnomalyScores(self):
        """
        Get anomaly scores for all samples
        Lower scores = more anomalous
        
        Returns:
            Array of anomaly scores
        """
        if self.anomaly_scores is None:
            self.predict()
        
        return self.anomaly_scores
    

    def getAnomalies(self, top_n=None):
        """
        Get the anomalous logs
        
        Args:
            top_n: If specified, return only top N most anomalous logs
        
        Returns:
            List of tuples: (ParsedLog, anomaly_score, log_text)
        """
        if self.predictions is None:
            self.predict()
        
        anomalies = []
        
        for i, (log, pred, score) in enumerate(zip(self.parsedData, self.predictions, self.anomaly_scores)):
            if pred == -1:  # Anomaly
                anomalies.append((log, score, self.logTexts[i]))
        
        # Sort by anomaly score (lowest first = most anomalous)
        anomalies.sort(key=lambda x: x[1])
        
        if top_n:
            return anomalies[:top_n]
        
        return anomalies   


    # Takes in ml model dictionary as parameter
    def retrain(self):
        return
    
    def printResults(self, show_all=False, top_n=10):
        """
        Print detection results
        
        Args:
            show_all: If True, print all logs. If False, only anomalies
            top_n: Number of top anomalies to show
        """
        if self.predictions is None:
            self.predict()
        
        if show_all:
            print("\n=== ALL LOGS ===")
            for log_text, pred, score in zip(self.logTexts, self.predictions, self.anomaly_scores):
                label = "ANOMALY" if pred == -1 else "NORMAL"
                print(f"[{label}] (score: {score:.4f}) {log_text}")
        else:
            print(f"\n=== TOP {top_n} ANOMALIES ===")
            anomalies = self.getAnomalies(top_n=top_n)
            
            for i, (log, score, log_text) in enumerate(anomalies, 1):
                print(f"\n{i}. Anomaly Score: {score:.4f}")
                print(f"   Text: {log_text}")
                print(f"   Timestamp: {log.timestamp if hasattr(log, 'timestamp') else 'N/A'}")
    