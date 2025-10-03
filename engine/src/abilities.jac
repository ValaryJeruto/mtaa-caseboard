# returns {"category":"...", "urgency":N, "agent":"..."}
walker ClassifyOne {
    has desc: str;
    can json with `root entry {
        # reuse the same rules you already have in walkers.jac
        let cat = /* call rule */ "Water";
        let urg = 3;
        let agent = "WaterDept";
        print("{\"category\":\"", cat, "\",\"urgency\":", str(urg), ",\"agent\":\"", agent, "\"}");
    }
}
with entry { ClassifyOne(desc="test") spawn root; }
