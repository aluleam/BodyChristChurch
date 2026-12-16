import argostranslate.package as package

pairs = [
    ("en", "fr"),
    ("fr", "en"),
    ("en", "sw"),
    ("sw", "en")
]

print("Updating translation model index...")
package.update_package_index()

available = package.get_available_packages()

installed = {
    (p.from_code, p.to_code)
    for p in package.get_installed_packages()
}

for source, target in pairs:

    if (source, target) in installed:
        print(f"ALREADY INSTALLED: {source} -> {target}")
        continue

    model = next(
        (
            p for p in available
            if p.from_code == source
            and p.to_code == target
        ),
        None
    )

    if model is None:
        print(f"UNAVAILABLE: {source} -> {target}")
        continue

    print(f"DOWNLOADING: {source} -> {target}")

    package.install_from_path(model.download())

    print(f"INSTALLED: {source} -> {target}")

print("\nMODEL INSTALLATION RESULTS")
print("-" * 40)

for model in package.get_installed_packages():
    print(f"{model.from_code} -> {model.to_code}")
