# Existing project: AI-Assisted SOC Detection and Response Lab

**Project link:** https://github.com/kumarmk23/AI-Assisted-SOC-Detection-Response-Lab

Three engineering challenges:

1. Correlating Sysmon process events in Wazuh and validating custom rule 100011 with MITRE ATT&CK T1082 without duplicating existing detection logic.
2. Integrating VirusTotal file-reputation enrichment and Gemini alert investigation while resolving Wazuh service-account access to the dedicated Python environment and keeping API credentials out of Git.
3. Designing a non-destructive active response for a dual-use Windows utility so the lab records evidence without automatically disrupting legitimate activity.

## Verification (supporting evidence, not additional challenge lines)

The public repository was retrieved at commit 8b97fbaeb06abc66fccd50ffacce4ff723cbedda. The sanitized custom rule XML and architecture, detection, AI integration and response documents support these challenges.

- [Detection rule](https://github.com/kumarmk23/AI-Assisted-SOC-Detection-Response-Lab/blob/8b97fbaeb06abc66fccd50ffacce4ff723cbedda/configs/local_rules.example.xml)
- [AI integration](https://github.com/kumarmk23/AI-Assisted-SOC-Detection-Response-Lab/blob/8b97fbaeb06abc66fccd50ffacce4ff723cbedda/docs/ai-integration.md)
- [Incident response](https://github.com/kumarmk23/AI-Assisted-SOC-Detection-Response-Lab/blob/8b97fbaeb06abc66fccd50ffacce4ff723cbedda/docs/incident-response.md)

Selection rationale: this is directly aligned with AI-assisted security operations, trust boundaries and human-validated response. No claim of machine-learning model development is made. The SOC repo documents a lab, not professional employment. The lab was not redeployed or retested in this assessment.
