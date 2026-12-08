from webapp import config


def render_footer():
    """HTML footer shown on every page."""
    return (
        f'<footer><p>{config.SITE_NAME}</p>'
        f'<p>Questions? <a href="mailto:{config.SUPPORT_EMAIL}">{config.SUPPORT_EMAIL}</a></p>'
        f'</footer>'
    )
