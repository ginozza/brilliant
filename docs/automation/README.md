# Scheduling and Events

Rules materialize when `brilliant automation tick` runs. Schedule this command using the absolute path to the installed executable via Task Scheduler, `cron`, or `launchd`, using the same user account and `BRILLIANT_HOME`. For a separate space, run `brilliant automation --space workshop tick`. No resident daemon is required. Scheduling creates local tasks and does not execute commands provided by models.

Use `brilliant automation on delivery "Review delivery"` and `brilliant automation emit delivery batch-001`. The key prevents duplicate events. Check `brilliant automation status` to verify processing. Webhook deliveries require a separate approved command. See [examples and limits](../domains/README.md).
