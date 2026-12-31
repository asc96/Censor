import asyncio
import time


def endpoint(route: str):
    print(f">> handling {route} request...")
    time.sleep(1)  # Simulate processing time  , Async func should not call time.sleep() as python 
    # await asyncio.sleep(1) # asyncio.sleep() is used inside async funcs
    print(f">> finished handling {route} request.")

def server():
    # Run test requests
    tests = (
        "GET /shipment?id=1",
        "PATCH /shipment?id=4",
        "GET /shipment?id=3"
    )

    start = time.perf_counter()

    # To run concurrently make sure python interpretor is aware of it as by default python is synchronous 
    # async with asyncio.TaskGroup() as task_group:
    #     for route in tests:
    #         # await endpoint(route )# await is used only inside async funcs
    #         task_group.create_task(endpoint(route))  # enables to handle concurrency
    for route in tests:
        endpoint(route)

    end = time.perf_counter()
    print(f"Time taken: {end - start:.2f}s")

# Run Server
# asyncio.run(server()) # asyncio is used to run async func at module level
server()