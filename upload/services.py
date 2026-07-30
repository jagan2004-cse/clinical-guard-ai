import os
import json
import pandas as pd
import numpy as np
from django.utils import timezone
from .models import Dataset, DatasetColumn

class DatasetParserService:
    @staticmethod
    def read_dataset_to_df(file_path_or_buffer, format_hint=None):
        """Reads CSV, Excel (.xlsx, .xls), or JSON file into Pandas DataFrame."""
        if hasattr(file_path_or_buffer, 'name'):
            ext = os.path.splitext(file_path_or_buffer.name)[1].lower()
        elif isinstance(file_path_or_buffer, str):
            ext = os.path.splitext(file_path_or_buffer)[1].lower()
        else:
            ext = f".{format_hint.lower()}" if format_hint else ".csv"

        if ext in ['.xlsx', '.xls'] or format_hint == 'EXCEL':
            df = pd.read_excel(file_path_or_buffer)
        elif ext == '.json' or format_hint == 'JSON':
            df = pd.read_json(file_path_or_buffer)
        else:
            # Default to CSV
            df = pd.read_csv(file_path_or_buffer)

        return df

    @staticmethod
    def process_and_save_dataset(dataset_obj, file_path):
        """Extracts dataset metadata, populates Dataset & DatasetColumn models, and returns DataFrame."""
        df = DatasetParserService.read_dataset_to_df(file_path, dataset_obj.file_format)
        
        total_records = len(df)
        total_cols = len(df.columns)
        
        if total_records == 0:
            raise ValueError("Uploaded dataset is empty.")

        # Calculate File size in KB
        if os.path.exists(file_path):
            file_size_kb = os.path.getsize(file_path) / 1024.0
        else:
            file_size_kb = 0.0

        # Calculate Missing %
        total_cells = total_records * total_cols
        total_missing = df.isnull().sum().sum()
        missing_pct = round((total_missing / total_cells) * 100, 2) if total_cells > 0 else 0.0

        # Calculate Duplicate %
        duplicate_rows = df.duplicated().sum()
        duplicate_pct = round((duplicate_rows / total_records) * 100, 2) if total_records > 0 else 0.0

        # Analyze Columns
        numeric_count = 0
        date_count = 0
        categorical_count = 0

        # Clear existing column records
        dataset_obj.columns.all().delete()

        for col in df.columns:
            col_series = df[col]
            missing_cnt = int(col_series.isnull().sum())
            missing_ratio = round((missing_cnt / total_records) * 100, 2) if total_records > 0 else 0.0
            unique_cnt = int(col_series.nunique(dropna=True))

            # Sample values for preview
            non_nulls = col_series.dropna().astype(str).tolist()
            samples = non_nulls[:5] if non_nulls else []

            # Detect Column Type
            is_numeric = pd.api.types.is_numeric_dtype(col_series)
            is_date = 'date' in col.lower() or 'time' in col.lower() or pd.api.types.is_datetime64_any_dtype(col_series)

            if is_numeric:
                detected_type = 'Numeric'
                numeric_count += 1
            elif is_date:
                detected_type = 'Date'
                date_count += 1
            else:
                detected_type = 'Categorical'
                categorical_count += 1

            DatasetColumn.objects.create(
                dataset=dataset_obj,
                column_name=str(col),
                detected_type=detected_type,
                missing_count=missing_cnt,
                missing_pct=missing_ratio,
                unique_count=unique_cnt,
                sample_values=samples
            )

        # Update dataset stats
        dataset_obj.total_records = total_records
        dataset_obj.total_columns = total_cols
        dataset_obj.file_size_kb = round(file_size_kb, 2)
        dataset_obj.missing_pct = missing_pct
        dataset_obj.duplicate_pct = duplicate_pct
        dataset_obj.numeric_cols_count = numeric_count
        dataset_obj.date_cols_count = date_count
        dataset_obj.categorical_cols_count = categorical_count
        dataset_obj.is_processed = True
        dataset_obj.processed_at = timezone.now()
        dataset_obj.save()

        return df

    @staticmethod
    def get_preview_data(df, num_rows=20):
        """Returns first num_rows of DataFrame formatted for HTML preview table."""
        preview_df = df.head(num_rows).replace({np.nan: None})
        headers = list(preview_df.columns)
        rows = preview_df.to_dict(orient='records')
        return {'headers': headers, 'rows': rows}
