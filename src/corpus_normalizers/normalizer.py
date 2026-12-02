"""Single entry point for normalizing a downloaded corpus.

Each corpus keeps its own rules in its module. This one only maps the corpus
name to that module.
"""

from src.corpus_normalizers import (
    acad_normalizer,
    bates_normalizer,
    bernstein_normalizer,
    bliss_normalizer,
    bloom_normalizer,
    bohannon_normalizer,
    braunwald_normalizer,
    brent_normalizer,
    brown_normalizer,
    capil_normalizer,
    champaign_normalizer,
    clark_normalizer,
    comptonpater_normalizer,
    davis_cdi_normalizer,
    davis_normalizer,
    demetras1_normalizer,
    demetras2_normalizer,
    ehs_normalizer,
    evans_normalizer,
    feldman_normalizer,
    garvey_normalizer,
    gathercole_normalizer,
    gelman_normalizer,
    gleason_normalizer,
    goad_normalizer,
    haggerty_normalizer,
    hall_normalizer,
    higginson_normalizer,
    hslld_normalizer,
    inkelas_normalizer,
    kuczaj_normalizer,
    macwhinney_normalizer,
    mccune_normalizer,
    mcmillan_normalizer,
    menn_normalizer,
    morisset_normalizer,
    nelson_normalizer,
    newengland_normalizer,
    newmanratner_normalizer,
    nicolopoulou_normalizer,
    nippold_normalizer,
    ocsc_normalizer,
    paidoenglish_normalizer,
    penney_normalizer,
    peters_normalizer,
    post_normalizer,
    providence_normalizer,
    rollins_normalizer,
    sachs_normalizer,
    vankleeck_normalizer,
)

_NORMALIZERS = {
    "ACAD": acad_normalizer.process_directory,
    "Bates": bates_normalizer.process_directory,
    "Bernstein": bernstein_normalizer.process_directory,
    "Bliss": bliss_normalizer.process_directory,
    "Bloom": bloom_normalizer.process_directory,
    "Bohannon": bohannon_normalizer.process_directory,
    "Braunwald": braunwald_normalizer.process_directory,
    "Brent": brent_normalizer.process_directory,
    "Brown": brown_normalizer.process_directory,
    "CAPIL": capil_normalizer.process_directory,
    "Champaign": champaign_normalizer.process_directory,
    "Clark": clark_normalizer.process_directory,
    "ComptonPater": comptonpater_normalizer.process_directory,
    "Davis": davis_normalizer.process_directory,
    "Davis-CDI": davis_cdi_normalizer.process_directory,
    "Demetras1": demetras1_normalizer.process_directory,
    "Demetras2": demetras2_normalizer.process_directory,
    "EHS": ehs_normalizer.process_directory,
    "Evans": evans_normalizer.process_directory,
    "Feldman": feldman_normalizer.process_directory,
    "Garvey": garvey_normalizer.process_directory,
    "Gathercole": gathercole_normalizer.process_directory,
    "Gelman": gelman_normalizer.process_directory,
    "Gleason": gleason_normalizer.process_directory,
    "Goad": goad_normalizer.process_directory,
    "Haggerty": haggerty_normalizer.process_directory,
    "Hall": hall_normalizer.process_directory,
    "Higginson": higginson_normalizer.process_directory,
    "HSLLD": hslld_normalizer.process_directory,
    "Inkelas": inkelas_normalizer.process_directory,
    "Kuczaj": kuczaj_normalizer.process_directory,
    "MacWhinney": macwhinney_normalizer.process_directory,
    "McCune": mccune_normalizer.process_directory,
    "McMillan": mcmillan_normalizer.process_directory,
    "Menn": menn_normalizer.process_directory,
    "Morisset": morisset_normalizer.process_directory,
    "Nelson": nelson_normalizer.process_directory,
    "NewEngland": newengland_normalizer.process_directory,
    "NewmanRatner": newmanratner_normalizer.process_directory,
    "Nicolopoulou": nicolopoulou_normalizer.process_directory,
    "Nippold": nippold_normalizer.process_directory,
    "OCSC": ocsc_normalizer.process_directory,
    "PaidoEnglish": paidoenglish_normalizer.process_directory,
    "Penney": penney_normalizer.process_directory,
    "Peters": peters_normalizer.process_directory,
    "Post": post_normalizer.process_directory,
    "Providence": providence_normalizer.process_directory,
    "Rollins": rollins_normalizer.process_directory,
    "Sachs": sachs_normalizer.process_directory,
    "VanKleeck": vankleeck_normalizer.process_directory,
}

SUPPORTED_CORPORA = tuple(_NORMALIZERS)


def normalize(corpus_name, source_dir, target_dir):
    """Copies one corpus into the normalized layout and stamps each transcript."""
    process = _NORMALIZERS.get(corpus_name)
    if process is None:
        raise ValueError(
            f"Unsupported corpus {corpus_name!r}. "
            f"Supported corpora: {', '.join(SUPPORTED_CORPORA)}."
        )
    process(source_dir, target_dir)
