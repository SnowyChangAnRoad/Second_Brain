"""M0.3 环境最小探针：Python 版本 / sqlite-vec / jieba / GPU Embedding 路线检测。"""

from __future__ import annotations

import importlib.util
import platform
import shutil
import sqlite3
import subprocess
import sys


def check_python() -> bool:
    version = platform.python_version()
    ok = sys.version_info[:2] == (3, 12)
    tag = "PASS" if ok else "FAIL"
    print(f"[{tag}] python: {version} ({sys.executable})")
    return ok


def check_sqlite_vec() -> bool:
    try:
        import sqlite_vec

        conn = sqlite3.connect(":memory:")
        conn.enable_load_extension(True)
        sqlite_vec.load(conn)
        conn.enable_load_extension(False)

        conn.execute("CREATE VIRTUAL TABLE vec_probe USING vec0(embedding float[3])")
        conn.execute(
            "INSERT INTO vec_probe(rowid, embedding) VALUES (?, ?)",
            (1, sqlite_vec.serialize_float32([1.0, 0.0, 0.0])),
        )
        conn.execute(
            "INSERT INTO vec_probe(rowid, embedding) VALUES (?, ?)",
            (2, sqlite_vec.serialize_float32([0.0, 1.0, 0.0])),
        )
        rows = conn.execute(
            "SELECT rowid, distance FROM vec_probe WHERE embedding MATCH ? ORDER BY distance LIMIT 3",
            (sqlite_vec.serialize_float32([0.95, 0.05, 0.0]),),
        ).fetchall()
        conn.close()

        ok = len(rows) == 2 and rows[0][0] == 1 and rows[0][1] < rows[1][1]
        tag = "PASS" if ok else "FAIL"
        print(
            f"[{tag}] sqlite-vec: version={sqlite_vec.__version__}, "
            f"sqlite={sqlite3.sqlite_version}, nearest_rowid={rows[0][0]}, distance={rows[0][1]:.4f}"
        )
        return ok
    except Exception as exc:  # noqa: BLE001 - 探针需记录精确失败原因
        print(f"[FAIL] sqlite-vec: {type(exc).__name__}: {exc}")
        return False


def check_jieba() -> bool:
    try:
        import jieba

        sentence = "双模型协作构建本地第二大脑知识库"
        tokens = [t for t in jieba.lcut(sentence) if t.strip()]
        ok = len(tokens) >= 2 and "".join(tokens) == sentence
        tag = "PASS" if ok else "FAIL"
        print(f"[{tag}] jieba: {tokens}")
        return ok
    except Exception as exc:  # noqa: BLE001
        print(f"[FAIL] jieba: {type(exc).__name__}: {exc}")
        return False


def check_nvidia_smi() -> dict[str, str] | None:
    exe = shutil.which("nvidia-smi")
    if not exe:
        print("[INFO] nvidia-smi: not found")
        return None
    try:
        out = subprocess.run(
            [
                exe,
                "--query-gpu=name,driver_version,memory.total,compute_cap",
                "--format=csv,noheader",
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=False,
        )
    except Exception as exc:  # noqa: BLE001
        print(f"[INFO] nvidia-smi: failed ({type(exc).__name__}: {exc})")
        return None
    if out.returncode != 0:
        print(f"[INFO] nvidia-smi: exit={out.returncode}, stderr={out.stderr.strip()}")
        return None
    line = out.stdout.strip().splitlines()[0] if out.stdout.strip() else ""
    parts = [p.strip() for p in line.split(",")]
    if len(parts) < 4:
        print(f"[INFO] nvidia-smi: unexpected output={line!r}")
        return None
    info = {
        "name": parts[0],
        "driver": parts[1],
        "memory": parts[2],
        "compute_cap": parts[3],
    }
    print(
        f"[INFO] nvidia-smi: {info['name']} | driver={info['driver']} | "
        f"vram={info['memory']} | compute_cap={info['compute_cap']}"
    )
    return info


def probe_torch() -> tuple[bool | None, str]:
    """返回 (CUDA 是否可用; None=未安装, 说明)。"""
    if importlib.util.find_spec("torch") is None:
        return None, "not installed"
    try:
        import torch

        cuda_build = torch.version.cuda
        if not torch.cuda.is_available():
            return False, f"torch={torch.__version__} cuda_build={cuda_build} (cuda unavailable)"
        x = torch.randn(64, 64, device="cuda")
        y = (x @ x.T).sum().item()
        name = torch.cuda.get_device_name(0)
        cap = torch.cuda.get_device_capability(0)
        return True, (
            f"torch={torch.__version__} cuda_build={cuda_build} "
            f"device={name} capability=sm_{cap[0]}{cap[1]} op_check={y:.1f}"
        )
    except Exception as exc:  # noqa: BLE001 - 需记录 no kernel image 等精确报错
        return False, f"{type(exc).__name__}: {exc}"


def probe_onnxruntime() -> tuple[bool | None, str]:
    if importlib.util.find_spec("onnxruntime") is None:
        return None, "not installed"
    try:
        import onnxruntime as ort

        providers = ort.get_available_providers()
        has_cuda = "CUDAExecutionProvider" in providers
        return has_cuda, f"version={ort.__version__} providers={providers}"
    except Exception as exc:  # noqa: BLE001
        return False, f"{type(exc).__name__}: {exc}"


def main() -> int:
    print("=" * 62)
    print("Second Brain M0 Environment Probe")
    print("=" * 62)
    results = [check_python(), check_sqlite_vec(), check_jieba()]

    gpu = check_nvidia_smi()
    torch_ok, torch_detail = probe_torch()
    ort_ok, ort_detail = probe_onnxruntime()
    print(f"[INFO] torch.cuda: {torch_detail}")
    print(f"[INFO] onnxruntime.cuda: {ort_detail}")

    is_sm120 = bool(gpu and gpu["compute_cap"].startswith("12."))
    if torch_ok or ort_ok:
        embedding_device = "gpu"
        route = "Torch CUDA 运算通过" if torch_ok else "ONNX 列出 CUDA provider，未验证推理"
    elif torch_ok is False or ort_ok is False:
        embedding_device = "gpu_unavailable"
        route = "未确认 CUDA 可用：sm_120 可检查 cu128+ wheel，或考虑 CPU fastembed"
    elif gpu and is_sm120:
        embedding_device = "pending_gpu_cu128_or_cpu"
        route = (
            "GPU 存在（RTX 5060 / sm_120），但 PyTorch/ONNX Runtime 尚未安装；"
            "优先 embed-gpu（torch cu128），或 embed-cpu（fastembed CPU fallback）"
        )
    elif gpu:
        embedding_device = "pending_gpu_or_cpu"
        route = "GPU 存在但 PyTorch/ONNX Runtime 尚未安装：按需安装 embed-gpu 或 embed-cpu"
    else:
        embedding_device = "cpu"
        route = "未检测到可用 NVIDIA GPU：可考虑 CPU fastembed"

    print("[INFO] embedding: 未验证，设备仅供参考；基础检查通过不代表 embedding 可用")
    print(f"[INFO] embedding_device: {embedding_device}")
    print(f"[INFO] embedding_route: {route}")

    core_ok = all(results)
    print("=" * 62)
    print(f"[{'PASS' if core_ok else 'FAIL'}] core checks (python312 + sqlite-vec + jieba)")
    return 0 if core_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
