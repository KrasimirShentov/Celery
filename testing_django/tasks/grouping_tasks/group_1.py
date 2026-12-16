from celery import group, shared_task

@shared_task
def add(a, b):
    return a + b

@shared_task
def multiply(x, y):
    return x * y

@shared_task
def divide(c, d):
    return c / d

@shared_task
def sum_results(results):
    return sum(results)