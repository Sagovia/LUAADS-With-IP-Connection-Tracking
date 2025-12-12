

from Log_Parsing_Module.ParsedLog import ParsedLog
from sklearn.feature_extraction.text import TfidfVectorizer

class VectorizationStrategies:

    """
    I feel like a lot of these strats are gonna be the same, so this might be unnecessary 
    """

    def __init__(self, parsedData:list[ParsedLog]):
        self.parsedData = parsedData
        self.vectorizer = TfidfVectorizer(max_features=1000, ngram_range = (1,2))

    def vectorizeDataSysLog(self):
        """
        - Msg is the most importatn field for anomaly detection. It contains error messagse, authetnication failures, system evetns, etc.
        - Log process will also be used.
        """
        # Prepare log data
        logTexts = []
        parsedLogSize = len(self.parsedData)
        for i in range(parsedLogSize):
            getProcess = self.parsedData[i].fields["process"]
            getMsg = self.parsedData[i].fields["msg"]
            text = getProcess + " : " + getMsg
            print(text)
            logTexts.append(text)

        # Convert data => numeric vectors
        vectorizedData = self.vectorizer.fit_transform(logTexts)

        #print data (test)
        print(f"Vectorized {len(logTexts)} logs into shape: {self.vectorizedData.shape}")

        return vectorizedData
    

    def vectorizeDataAuthLog(self):
        """
        - Msg is the most importatn field for anomaly detection. It contains error messagse, authetnication failures, system evetns, etc.
        - Log process will also be used.
        """
        # Prepare log data
        logTexts = []
        parsedLogSize = len(self.parsedData)
        for i in range(parsedLogSize):
            getProcess = self.parsedData[i].fields["process"]
            getMsg = self.parsedData[i].fields["msg"]
            text = getProcess + " : " + getMsg
            print(text)            
            logTexts.append(text)

        # Convert data => numeric vectors
        vectorizedData = self.vectorizer.fit_transform(logTexts)

        #print data (test)
        print(f"Vectorized {len(logTexts)} logs into shape: {self.vectorizedData.shape}")

        return vectorizedData