param(
    [string]$Config = "config.json",
    [string]$Month = ""
)

$ErrorActionPreference = "Stop"

if ($Month -eq "") {
    $today = Get-Date
    $previous = $today.AddMonths(-1)
    $Month = $previous.ToString("yyyy-MM")
}

python -m qbo_mileage generate --config $Config --month $Month
