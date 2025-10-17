# init_gx_project.py
# GX 설정 파일(great_expectation.yml)에 데이터 소스(Datasource) 추가 
import great_expectations as gx
from great_expectations.checkpoint import Checkpoint
import os

# GX 컨텍스트 생성
context = gx.get_context()

# 데이터 소스 추가
datasource_name = "data_quality_datasource"

# Pandas 데이터소스 설정
datasource_config = {
    "name": datasource_name,
    "class_name": "Datasource",
    "execution_engine": {
        "class_name": "PandasExecutionEngine"
    },
    "data_connectors": {
        "default_runtime_data_connector": {
            "class_name": "RuntimeDataConnector",
            "batch_identifiers": ["default_identifier_name"]
        }
    }
}

try:
    context.add_datasource(**datasource_config)
    print(f"데이터소스 '{datasource_name}' 생성 완료")
except Exception as e:
    print(f"데이터소스가 이미 존재하거나 오류 발생: {e}")