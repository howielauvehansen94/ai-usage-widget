.pragma library

// Keep ungrouped allowances in their original order. Each named model
// group gets its own row with the short window on the left, like Codex.
function allowanceRows(limits) {
    var rows = []
    for (const limit of limits) {
        const name = limit.groupName || ""
        let row = rows.find(item => item.name === name)
        if (!row) {
            row = { name: name, limits: [] }
            rows.push(row)
        }
        row.limits.push(limit)
    }
    for (const row of rows) {
        if (row.name) row.limits.sort((a, b) => (a.windowMinutes || Infinity) - (b.windowMinutes || Infinity))
    }
    return rows
}

function selectedLimit(provider, limitPreference) {
    var limits = provider && provider.account && provider.account.limits ? provider.account.limits : []
    if (limits.length === 0) return null
    if (provider.provider?.id === "antigravity") {
        // Match the settings order by bucket ID, independent of the CLI's display order.
        var bucket = ["", "gemini-5h", "gemini-weekly", "3p-5h", "3p-weekly"][limitPreference]
        if (bucket) return limits.find(limit => limit.id === bucket) || null
        return limits.reduce((highest, limit) => limit.usedPercent > highest.usedPercent ? limit : highest)
    }
    // 0 = first available, 1 = short window, 2 = weekly
    if (limitPreference === 2) {
        for (var i = 0; i < limits.length; i++) {
            if (Number(limits[i].windowMinutes) === 10080) return limits[i]
        }
    } else if (limitPreference === 1) {
        for (var j = 0; j < limits.length; j++) {
            var minutes = Number(limits[j].windowMinutes)
            if (minutes > 0 && minutes < 10080) return limits[j]
        }
    }
    return limits[0]
}
