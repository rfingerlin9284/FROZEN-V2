import importlib
import asyncio
import inspect
import pytest


def test_run_autonomous_imports_engine():
    """Ensure run_autonomous.py can import the engine and the engine has a start method."""
    module = importlib.import_module('run_autonomous')
    # The run_autonomous module selects _Engine symbol at runtime
    assert hasattr(module, '_Engine'), "run_autonomous.py must expose _Engine" 
    Engine = getattr(module, '_Engine')
    # Engine must be instantiable
    inst = Engine(pin=0)
    # Ensure it implements start_ghost_trading (async callable)
    assert hasattr(inst, 'start_ghost_trading'), "Engine must implement start_ghost_trading()"
    meth = getattr(inst, 'start_ghost_trading')
    assert inspect.iscoroutinefunction(meth) or callable(meth), "start_ghost_trading must be a coroutine function or callable"


@pytest.mark.asyncio
async def test_stub_engine_can_heartbeat(monkeypatch):
    """If the real engine is absent, ensure the stub engine heartbeats and doesn't crash immediately."""
    mod = importlib.import_module('run_autonomous')
    Engine = getattr(mod, '_Engine')
    inst = Engine(pin=0)
    # If start_ghost_trading is not coroutine, we skip this test
    if not asyncio.iscoroutinefunction(inst.start_ghost_trading):
        pytest.skip("start_ghost_trading is not async; skipping coroutine heartbeat test")
    # Run the coroutine for a short time and then cancel
    coro = inst.start_ghost_trading()
    task = asyncio.create_task(coro)
    await asyncio.sleep(0.5)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass
