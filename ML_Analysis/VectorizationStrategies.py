from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline


# All functions here return an sklearn ColumnTransformer, which is responsible for
# vectorizing the columns in the pandas DataFrames


# Have timeFetchedDay, timeFetchedHour, timestampDay, timestampHour, hostname, process, pid, msg
# Both syslog and authlog have same format, so just do this for ease of use
def syslogAndAuthlogProcessingStrategy():
    numericValues = ["pid", "timeFetchedDay", "timeFetchedHour", "timestampDay", "timestampHour"]
    singleWordValues = ["hostname", "process"]


    vectorizer = ColumnTransformer(
        transformers=[
            ("numericValues", StandardScaler(), numericValues),
            ("singleWordValues", OneHotEncoder(handle_unknown="ignore", sparse_output=False), singleWordValues),
            ("manyWordValues", TfidfVectorizer(max_features=1000), "msg") # TODO make long messages less likely to be seen as anomalous
        ],
        remainder="drop",
        transformer_weights= {
            "numericValues" : 1,
            "singleWordValues": 1,
            "manyWordValues" : 0.3 # TEST, reduce weight of msg field
        }
    )

    return vectorizer


def syslogVectorizerStrategy() -> ColumnTransformer:
    return syslogAndAuthlogProcessingStrategy()

def authlogVectorizerStrategy() -> ColumnTransformer:
    return syslogAndAuthlogProcessingStrategy()



def networkLogVectorizerStrategy() -> ColumnTransformer:
    numericValues = ["localPort", "remotePort", "pid", "timeFetchedDay", "timeFetchedHour", "isOutgoing"]
    singleWordValues = ["remoteIPAddress", "processName", "city", "country"]


    vectorizer = ColumnTransformer(
        transformers=[
            ("numericValues", StandardScaler(), numericValues),
            ("singleWordValues", OneHotEncoder(handle_unknown="ignore", sparse_output=False), singleWordValues),
        ],
        remainder="drop",
        transformer_weights= {
            "numericValues" : 1,
            "singleWordValues": 1
        }
    )

    return vectorizer
