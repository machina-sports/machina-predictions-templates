import json


def merge_video_segments(request_data):
    """
    Merge retry video segment results into the original array.
    Replaces None entries in the original array with successful retry results,
    maintaining order.

    Parameters:
        original_paths: List of video paths (may contain None for failed segments)
        retry_paths: List of video paths from retry attempts (parallel to failed indices)
        failed_indices: List of indices that were retried

    Returns: {status, data, message} with merged turn_video_paths
    """
    try:
        if isinstance(request_data, str):
            try:
                request_data = json.loads(request_data)
            except Exception:
                pass

        if not isinstance(request_data, dict):
            request_data = {}

        params = request_data.get('params', request_data)
        if not isinstance(params, dict):
            params = {}

        original_paths = params.get('original_paths', [])
        retry_paths = params.get('retry_paths', [])
        failed_indices = params.get('failed_indices', [])

        if not isinstance(original_paths, list):
            original_paths = []
        if not isinstance(retry_paths, list):
            retry_paths = []
        if not isinstance(failed_indices, list):
            failed_indices = []

        # Merge: replace None entries at failed_indices with retry results
        merged = list(original_paths)
        for i, idx in enumerate(failed_indices):
            if i < len(retry_paths) and idx < len(merged):
                if retry_paths[i] is not None:
                    merged[idx] = retry_paths[i]

        still_failed = sum(1 for p in merged if p is None)

        return {
            "status": True,
            "data": {
                "turn_video_paths": merged,
                "total_segments": len(merged),
                "successful_segments": len(merged) - still_failed,
                "still_failed": still_failed,
                "retried_count": len(failed_indices),
                "retry_successes": sum(1 for p in retry_paths if p is not None)
            },
            "message": f"Merged {len(retry_paths)} retry results into {len(original_paths)} segments. {still_failed} still failed."
        }

    except Exception as e:
        return {
            "status": False,
            "data": {"error": str(e)},
            "message": f"Merge video segments failed: {str(e)}"
        }
