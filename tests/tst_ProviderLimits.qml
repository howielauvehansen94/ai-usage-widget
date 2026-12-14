import QtTest
import "../plasmoid/package/contents/ui/ProviderLimits.js" as ProviderLimits

TestCase {
    name: "ProviderLimits"

    function test_antigravityAllowanceRows() {
        const limits = [
            { groupName: "Gemini", windowMinutes: 10080 },
            { groupName: "Gemini", windowMinutes: 300 },
            { groupName: "Claude and GPT", windowMinutes: 10080 }
        ]
        const rows = ProviderLimits.allowanceRows(limits)
        compare(rows.length, 2)
        compare(rows[0].name, "Gemini")
        compare(rows[0].limits.map(limit => limit.windowMinutes), [300, 10080])
        compare(rows[1].name, "Claude and GPT")
        compare(rows[1].limits, [limits[2]])
        compare(limits[0].windowMinutes, 10080)
    }

    function test_ungroupedAllowancesKeepTheirOrder() {
        const limits = [{ windowMinutes: 300 }, { windowMinutes: 10080 }, { label: "Credits" }]
        compare(ProviderLimits.allowanceRows(limits), [{ name: "", limits: limits }])
        compare(ProviderLimits.allowanceRows([]), [])
    }

    function test_antigravitySelection() {
        const provider = {
            provider: { id: "antigravity" },
            account: { limits: [
                { id: "gemini-weekly", usedPercent: 25 },
                { id: "gemini-5h", usedPercent: 0 },
                { id: "3p-weekly", usedPercent: 20 },
                { id: "3p-5h", usedPercent: 80 }
            ] }
        }
        compare(ProviderLimits.selectedLimit(provider, 0).id, "3p-5h")
        compare(ProviderLimits.selectedLimit(provider, 1).id, "gemini-5h")
        compare(ProviderLimits.selectedLimit(provider, 2).id, "gemini-weekly")
        compare(ProviderLimits.selectedLimit(provider, 3).id, "3p-5h")
        compare(ProviderLimits.selectedLimit(provider, 4).id, "3p-weekly")

        provider.account.limits.pop()
        compare(ProviderLimits.selectedLimit(provider, 3), null)
        compare(ProviderLimits.selectedLimit(provider, 0).id, "gemini-weekly")
    }

    function test_windowSelection() {
        const limits = [{ windowMinutes: 300, usedPercent: 5 }, { windowMinutes: 10080, usedPercent: 90 }]
        for (const id of ["codex", "claude"]) {
            const provider = { provider: { id: id }, account: { limits: limits } }
            compare(ProviderLimits.selectedLimit(provider, 0), limits[0])
            compare(ProviderLimits.selectedLimit(provider, 1), limits[0])
            compare(ProviderLimits.selectedLimit(provider, 2), limits[1])
        }
    }
}
