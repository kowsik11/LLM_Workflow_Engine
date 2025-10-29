from lwe.engine.compiler.compiler import WorkflowCompiler


def test_compile_basic_workflow():
    compiler = WorkflowCompiler()
    spec = compiler.compile(
        {
            "version": 1,
            "name": "demo",
            "entry": "start",
            "nodes": {
                "start": {
                    "kind": "python",
                    "fn": "read_json",
                    "args": {"path": "input.json"},
                    "next": "end",
                },
                "end": {"kind": "python", "fn": "write_json", "args": {"path": "out.json", "data": {}}},
            },
        }
    )
    assert spec.entry == "start"
    assert "end" in spec.nodes
