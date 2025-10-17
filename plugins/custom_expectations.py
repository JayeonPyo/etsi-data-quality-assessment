# custom_expectations.py
#기초 품질 검증 (행 전체가 동일한 중복 데이터 찾아내는 규칙, 날짜 형식이 맞는 지 체크)
from great_expectations.execution_engine import PandasExecutionEngine
from great_expectations.expectations.expectation import ColumnMapExpectation
from great_expectations.expectations.metrics import (
    ColumnMapMetricProvider,
    column_condition_partial,
)
import pandas as pd
from typing import Optional

# 1. Redundancy (중복) 체크를 위한 커스텀 Expectation
class ExpectNoDuplicateRows(ColumnMapExpectation):
    """전체 행의 중복을 체크하는 커스텀 Expectation"""
    
    metric_dependencies = ("table.row_count",)
    
    @classmethod
    def _atomic_prescriptive_template(cls, **kwargs):
        return "데이터셋에 중복된 행이 없어야 합니다."
    
    def validate_configuration(self, configuration: Optional[dict] = None) -> None:
        super().validate_configuration(configuration)


# 2. Timeliness (적시성) - 날짜 형식 검증
class ExpectColumnValuesToBeValidDate(ColumnMapExpectation):
    """날짜 형식이 올바른지 검증"""
    
    map_metric = "column_values.valid_date"
    
    @classmethod
    def _atomic_prescriptive_template(cls, **kwargs):
        return "모든 날짜 값이 YYYY-MM-DD 형식이어야 합니다."


class ColumnValuesValidDate(ColumnMapMetricProvider):
    """날짜 유효성을 체크하는 메트릭"""
    
    metric_name = "column_values.valid_date"
    
    @column_condition_partial(engine=PandasExecutionEngine)
    def _pandas(cls, column, **kwargs):
        def is_valid_date(val):
            if pd.isna(val):
                return False
            try:
                pd.to_datetime(val, format='%Y-%m-%d')
                return True
            except:
                return False
        
        return column.apply(is_valid_date)