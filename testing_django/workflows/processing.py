from celery import chord, chain

from tasks.grouping_tasks.group_1 import (
    add,
    multiply,
    sum_results
)


def process_numbers():

    workflow = chain(
        chord(
            [
                add.s(10, 20),
                add.s(30, 40),
                add.s(50, 60)
            ],
            sum_results.s()
        ),

        multiply.s(10)
    )

    return workflow.apply_async()