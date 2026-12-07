from app.services.claim_extraction.figures import extract_normalized_figures


def test_extract_normalized_figures_handles_currency_percent_and_scale():
    figs = extract_normalized_figures("Budget rose by 12.5% to $4.2 billion across 300 districts.")
    assert len(figs) == 3
    assert figs[0].kind == "percentage" and figs[0].value == 12.5
    assert figs[1].kind == "currency" and figs[1].currency == "$" and figs[1].value == 4_200_000_000.0
    assert figs[2].kind == "quantity" and figs[2].value == 300.0
