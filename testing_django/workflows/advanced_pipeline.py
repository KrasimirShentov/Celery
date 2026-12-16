from celery import chord, chain
from tasks.advanced_tasks.pipeline_1 import (
    process_batch,
    combine_results,
    calculate_average,
    apply_multiplication
)

def run_pipeline(batches, factor = 10):
    if not batches:
        raise ValueError("At least one batch must be given")

    workflow = chain(

        chord(
            [
                process_batch.s(batch)
                for batch in batches
            ],
            combine_results.s()
        ),
        calculate_average.s(),
        apply_multiplication.s(factor)
    )

    return workflow.apply_async()