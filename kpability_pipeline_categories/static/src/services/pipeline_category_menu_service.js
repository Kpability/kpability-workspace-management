import { rpcBus } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";
import { _t } from "@web/core/l10n/translation";

// Refresh this browser after a successful category edit, including native
// archive/unarchive and delete. No global controller patch or page reload.
registry.category("services").add("pipeline_category_menu", {
    dependencies: ["menu", "notification"],
    start(env, { menu, notification }) {
        const methods = new Set([
            "create", "write", "web_save", "unlink",
            "action_archive", "action_unarchive", "toggle_active",
        ]);
        rpcBus.addEventListener("RPC:RESPONSE", ({ detail: { data, error, result } }) => {
            if (
                data.params?.model === "crm.pipeline.category" &&
                methods.has(data.params.method) &&
                !error && result !== false
            ) {
                menu.reload().catch(() => notification.add(
                    _t("Category saved. Reload the page to refresh the Sales menu."),
                    { type: "warning" }
                ));
            }
        });
    },
});
