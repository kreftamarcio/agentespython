#!/usr/bin/env python3
"""Snippets Python extraídos da skill gcp-spark"""

# --- Snippet #1 ---
        PROJECT_ID = "<PROJECT_ID>"
        REGION = "<REGION>"
        RUNTIME_PROFILE = "<RUNTIME_PROFILE_ID>"

# --- Snippet #2 ---
        # %pip install -U 'google-cloud-spark-connect[client,interactive]~=2.2'
        from google.cloud.managed_spark_connect import ManagedSparkSession

        spark = (
            ManagedSparkSession.builder
            .projectId(PROJECT_ID)
            .location(REGION)
            .runtimeProfile(RUNTIME_PROFILE)
            .getOrCreate()
        )

# --- Snippet #3 ---
        from google.cloud.managed_spark_connect import ManagedSparkSession

        spark = (
            ManagedSparkSession.builder.projectId("<PROJECT_ID>")
            .location("<REGION>")
            .getOrCreate()
        )

# --- Snippet #4 ---
        import logging

        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
        )

