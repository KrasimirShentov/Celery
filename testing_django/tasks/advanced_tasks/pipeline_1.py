from celery import shared_task

@shared_task
def process_batch(numbers):
    return sum(numbers)

@shared_task
def combine_results(results):
    return {
        "total": sum(results),
        "count": len(results),
        "results": results
    }

@shared_task
def calculate_average(data):
    data['average'] = data["total"] / data["count"]
    return data

@shared_task
def apply_multiplication(data, factor):
    data['multiplied_results'] = data["average"] * factor
    return data
