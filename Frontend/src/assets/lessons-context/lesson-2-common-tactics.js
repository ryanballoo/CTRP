const content = `# Common Phishing Tactics

Attackers use **predictable patterns**. Learn to spot them in **5 seconds**.

---

### Red Flags

| Tactic | Example |
|-------|--------|
| **Urgency** | "Your account will be locked in 1 hour!" |
| **Spoofed Sender** | \`support@paypaI.com\` (note the "I") |
| **Generic Greeting** | "Dear User" instead of your name |
| **Suspicious Links** | Hover → \`http://login-secure.net\` |
| **Unexpected Attachments** | \`invoice.pdf.exe\` |

---

### Real Example

> **From**: Amazon Support \`<amaz0n-alert@secure-notify.com>\`  
> **Subject**: Your account is locked! Click here to verify  
> **Link**: \`http://amazon-verification.co/login\`

**Red Flag**: Domain is **not** \`amazon.com\`

---

**Pro Tip**:  
> **Never click a link in an email.**  
> Type the website manually: \`amazon.com\``;

export default content;