# SoccerMon attribution and data use

The included `data/raw/subjective.zip` is from SoccerMon, Zenodo record 10033832, DOI https://doi.org/10.5281/zenodo.10033832, published under Creative Commons Attribution 4.0 International (CC BY 4.0): https://creativecommons.org/licenses/by/4.0/ .

Credit: Midoglu, C., Winther, A. K., Boeker, M., et al. (2024). A large-scale multivariate soccer athlete health, performance, and position monitoring dataset. Scientific Data 11, 553. https://doi.org/10.1038/s41597-024-03386-x . See the original source for the complete creator list.

Changes: wide subjective tables reshaped into anonymized athlete-day records; source dates parsed; missing observations preserved; fatigue burden derived as 6 minus source freshness score; session workload recomputed as RPE × minutes; calendar windows, features and future-readiness labels generated under the documented protocol. These transformations, fitted models and evaluation results are this project's work, not results endorsed by the dataset authors.

Archive MD5: a3e86aeca611f77c9331a535eae00bf7. SHA-256 and processed hashes are in research/data_manifest.json. Original archive is unmodified. Source loader inspected as a reference, not copied. Third-party Python/JavaScript package licenses remain those of their respective authors.

This project adds no real names or demographics. Preserve this attribution when sharing permitted derivative data. Keep local submissions and staff review notes private. Raw data, model binaries and SQLite are excluded from Git by default.
