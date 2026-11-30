from dash import html

icons = {
    "home": "fas fa-house"
}


def get_breadcrum(names_component, pathnames, id_name):

    elems = []

    for i, (name, pathname) in enumerate(zip(names_component, pathnames)):
        classname = "last-elem" if (i == len(names_component) - 1) else ""

        if name in icons:
            if classname != "last-elem":
                elems.append(html.Button(html.I(className=icons[name]), id={"type": id_name, "index": i}, title=pathname))
            else:
                elems.append(html.Button(html.I(className=icons[name] + " " + classname)))
        else:
            elems.append(html.Button(html.Span(name, className=classname), id={"type": id_name, "index": i}, title=pathname, className=classname))

        if classname != "last-elem":
            elems.append(html.I(className="fas fa-chevron-right separator", **{"aria-hidden": "true"}))

    return html.Nav(elems, className="breadcrumb", **{"aria-label": "Ruta de navegación"})
