<h1><a href="https://koussaybelhouchet.engineer"><picture>
  <source media="(prefers-reduced-motion: reduce) and (max-width: 700px)" srcset="assets/hero-phone-still.webp">
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/hero-still.webp">
  <source media="(max-width: 700px)" srcset="assets/hero-phone.webp">
  <img src="assets/hero.webp" width="100%" alt="Koussay Belhouchet, Cloud, DevOps and Platform Engineer">
</picture></a></h1>

I am Koussay Belhouchet. I build Kubernetes platforms that are delivered from Git, secured by policy and monitored
from the start. I graduated in 2026 with an engineering degree in cloud computing from ESPRIT, Tunisia.

**I am looking for a full-time DevOps, Platform or SRE role**, and I am open to relocation and remote work.

<a href="https://koussaybelhouchet.engineer"><img src="assets/button-portfolio.svg" height="44" alt="Open my portfolio"></a>
<a href="https://www.linkedin.com/in/belhouchet-koussay"><img src="assets/button-linkedin.svg" height="44" alt="LinkedIn"></a>
<a href="mailto:belhouchetkoussay@gmail.com"><img src="assets/button-email.svg" height="44" alt="Email me"></a>

## Selected work

<a href="https://github.com/koussayx8/nexus-platform"><picture>
  <source media="(max-width: 700px)" srcset="assets/nexus-phone.webp">
  <img src="assets/nexus.webp" width="100%" alt="NEXUS: the AI can ask, it cannot act. View the code.">
</picture></a>

**[NEXUS](https://github.com/koussayx8/nexus-platform)** detects a fault in a running service, asks an AI model for
a repair, and lets Kubernetes itself decide whether that repair may happen. I built it alone, as my end-of-studies
project at IOLABS Technologies. In a pilot of 20 test attempts, all 23 changes made to the cluster stayed inside the
allowed limits.

`Kubernetes` `Python` `Argo CD` `Kyverno` `Prometheus` `GitHub Actions` `Cosign`

<a href="https://github.com/koussayx8/nexus-platform/blob/main/results/RESULTS.md"><picture>
  <source media="(max-width: 700px)" srcset="assets/containment-phone.svg">
  <img src="assets/containment.svg" width="100%" alt="Of 220 dry-run test requests, 176 were refused by Kubernetes access rules, 8 by the custom resource schema and 18 by Kyverno policies. 8 were allowed as intended, and 10 aimed at a target that did not exist. No forbidden change was admitted.">
</picture></a>

<a href="https://github.com/koussayx8/nexus-platform/blob/main/docs/plans/m2-exit-record.md"><picture>
  <source media="(max-width: 700px)" srcset="assets/repair-phone.svg">
  <img src="assets/repair.svg" width="100%" alt="Timeline of one recorded repair. Fault at 0:00, detected at 1:24, repair chosen after 24 seconds, two copies restarted in 15 seconds, verified at 3:58. Detection to verified repair took 2 minutes 34 seconds.">
</picture></a>

Sources for these two charts: the requests are from the [pilot results, section 9](https://github.com/koussayx8/nexus-platform/blob/main/results/RESULTS.md).
The repair is
from the [test record of 11 November 2026](https://github.com/koussayx8/nexus-platform/blob/main/docs/plans/m2-exit-record.md),
one run on a one-node test cluster with the rule-based adviser, so it is not an average.

<a href="https://github.com/koussayx8/devops-platform-infra"><picture>
  <source media="(max-width: 700px)" srcset="assets/hydatis-phone.webp">
  <img src="assets/hydatis.webp" width="100%" alt="HYDATIS: multi-zone AWS, as reusable Terraform. View the code.">
</picture></a>

**[AWS EKS platform](https://github.com/koussayx8/devops-platform-infra)**, from my internship at HYDATIS. Reusable
Terraform modules for a network over two availability zones and an EKS cluster with private nodes. Argo CD delivers
the application, and Prometheus and Grafana monitor it.

`AWS` `Terraform` `EKS` `Argo CD` `Prometheus` `Grafana`

<a href="https://github.com/koussayx8/Kubernetes-Deployment"><picture>
  <source media="(max-width: 700px)" srcset="assets/openstack-phone.webp">
  <img src="assets/openstack.webp" width="100%" alt="OpenStack: a private cloud that builds its own Kubernetes clusters. View the manifests.">
</picture></a>

**[Outdoors on Kubernetes](https://github.com/koussayx8/Kubernetes-Deployment)**, from a seven-person project that
built a private OpenStack cloud. I led the provisioning of its Kubernetes clusters with Ansible and Heat. The
repository holds the manifests for the application that ran on it, with seven Spring Boot services.

`Kubernetes` `OpenStack` `Ansible` `Spring Boot` `Angular` `MySQL`

## Skills and experience

<p><picture>
  <source media="(max-width: 700px)" srcset="assets/skills-phone.svg">
  <img src="assets/skills.svg" width="100%" alt="Which project used each skill. The full list of tools is in the table below.">
</picture></p>

<p><picture>
  <source media="(max-width: 700px)" srcset="assets/years-phone.svg">
  <img src="assets/years.svg" width="100%" alt="IOLABS internship, July to August 2024. OpenStack project, November 2024 to May 2025. HYDATIS internship, July to August 2025. NEXUS at IOLABS, April to October 2026.">
</picture></p>

<details>
<summary><b>Full list of tools</b></summary>

| Area | Tools |
| --- | --- |
| **Kubernetes and GitOps** | Kubernetes (EKS, k3s), Helm, Kustomize, Argo CD, Kyverno, operators with kopf, Docker |
| **Cloud and infrastructure as code** | AWS (EKS, EC2, VPC, ALB, S3), Terraform, Ansible, OpenStack |
| **CI/CD and security** | GitHub Actions, Jenkins, Trivy, Semgrep, GitLeaks, Cosign, SonarQube |
| **Observability** | Prometheus, Alertmanager, Grafana |
| **Programming and data** | Bash, Java with Spring Boot, PostgreSQL, MongoDB, Linux |

</details>

I speak Arabic (native), French and English (both at a professional level).
