from crontab import CronTab

try:
    from croniter import croniter as _croniter
    _HAS_CRONITER = True
except ImportError:
    _croniter = None
    _HAS_CRONITER = False


CRONITER_ALIASES = {
    "@hourly", "@daily", "@midnight", "@weekly",
    "@monthly", "@yearly", "@annually",
}

ALIAS_EQUIVALENTS = {
    "0 * * * *": "@hourly",
    "0 0 * * *": "@daily",
    "0 0 * * 0": "@weekly",
    "0 0 1 * *": "@monthly",
    "0 0 1 1 *": "@yearly",
}

DOW_MAP = {
    "SUN": "0", "MON": "1", "TUE": "2", "WED": "3",
    "THU": "4", "FRI": "5", "SAT": "6",
}

_VALIDATED = set()


def _get_cron():
    return CronTab(user=True)


def _normalize_dow(value):
    s = str(value).strip().upper()
    return DOW_MAP.get(s, str(value).strip())


def _format_schedule(job):
    special = getattr(job, "special", "") or ""
    if special:
        return special
    minute = str(job.minute).strip()
    hour = str(job.hour).strip()
    day = str(job.day).strip()
    month = str(job.month).strip()
    dow = _normalize_dow(job.dow)
    raw = " ".join([minute, hour, day, month, dow])
    return ALIAS_EQUIVALENTS.get(raw, raw)


def _job_to_dict(index, job):
    return {
        "index": index,
        "command": job.command,
        "schedule": _format_schedule(job),
        "enabled": job.is_enabled(),
        "comment": job.comment or "",
        "user": job.user,
    }


def list_jobs():
    cron = _get_cron()
    return [_job_to_dict(i, job) for i, job in enumerate(cron)]


def _apply_schedule(job, schedule):
    sched = schedule.strip()
    if sched.lower() == "@reboot":
        job.special = "@reboot"
        return
    job.special = ""
    job.setall(sched)


def add_job(command, schedule, comment=""):
    cron = _get_cron()
    job = cron.new(command=command, comment=comment)
    _apply_schedule(job, schedule)
    cron.write()
    return True, ""


def update_job(index, command, schedule, comment=""):
    cron = _get_cron()
    jobs = list(cron)
    if index < 0 or index >= len(jobs):
        return False, "Job index out of range"
    job = jobs[index]
    job.command = command
    job.comment = comment
    _apply_schedule(job, schedule)
    cron.write()
    return True, ""


def delete_job(index):
    cron = _get_cron()
    jobs = list(cron)
    if index < 0 or index >= len(jobs):
        return False, "Job index out of range"
    cron.remove(jobs[index])
    cron.write()
    return True, ""


def set_enabled(index, enabled):
    cron = _get_cron()
    jobs = list(cron)
    if index < 0 or index >= len(jobs):
        return False, "Job index out of range"
    jobs[index].enable(enabled)
    cron.write()
    return True, ""


def validate_schedule(schedule):
    expr = schedule.strip()
    if not expr:
        return False, "Schedule cannot be empty"
    key = expr.lower()
    if key in _VALIDATED:
        return True, ""
    if key == "@reboot" or key in CRONITER_ALIASES:
        _VALIDATED.add(key)
        return True, ""
    if not _HAS_CRONITER:
        return False, "croniter is not installed"
    if _croniter.is_valid(expr):
        _VALIDATED.add(key)
        return True, ""
    return False, f"Invalid cron expression: {expr}"