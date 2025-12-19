import panel as pn
from nflapi import NFLAPI
import sankey as sk

pn.extension()

api = NFLAPI()
api.load_nfl("nfl.csv")


position = pn.widgets.RadioButtonGroup(name="Fantasy Position", options=api.get_positions(), value='All')
ppr = pn.widgets.IntSlider(name="Minimum PPR", start=0, end=500, step=5, value=200)
singular = pn.widgets.Toggle(name="Singular Teams?", value=True)
player_count = pn.widgets.StaticText(name="Players Found", value="0")
width = pn.widgets.IntSlider(name="Width", start=250, end=2000, step=50, value=1000)
height = pn.widgets.IntSlider(name="Height", start=200, end=2500, step=50, value=800)

def get_data(position, ppr, singular):
    global local
    local = api.extract_local_network(position, ppr, singular)
    table = pn.widgets.Tabulator(local, selectable=False)
    player_count.value = str(len(local))
    return table


def get_plot(position, ppr, singular, width, height):
    global local
    fig = sk.make_sankey(local, "FantPos", "Player_Info", vals="PPR", width=width, height=height)
    return fig

data = pn.bind(get_data, position, ppr, singular)
plot = pn.bind(get_plot, position, ppr, singular, width, height)

get_data(position.value, ppr.value, singular.value)

card_width = 500

search_card = pn.Card(
    pn.Column(
        position,
        ppr,
        singular,
        player_count
    ),
    title="Filter Players", width=card_width, collapsed=False
)


plot_card = pn.Card(
    pn.Column(
        # Widget 1
        width,
        # Widget 2
        height
        # Widget 3
    ),
    title="Plot Resolution", width=card_width, collapsed=False
)

layout = pn.template.FastListTemplate(
    title="NFL Fantasy 2024 PPR Statistics",
    sidebar=[
        search_card,
        plot_card,
    ],
    theme_toggle=False,
    main=[
        pn.Tabs(
            ("Data", data),
            ("Network", plot),
            active=1
        )
    ],
    header_background='#00008B'

).servable()

layout.show()