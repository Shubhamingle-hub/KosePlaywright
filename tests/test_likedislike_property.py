from pages.koseapp_likedislike_property_page import LikedislikePropertyPage

def test_like_dislike_properties(logged_in_page, base_url):
    page = logged_in_page
    likedislike_page = LikedislikePropertyPage(page, base_url)

    likedislike_page.open_property_search()
    reactions = []
    try:
        reactions.append(likedislike_page.toggle_reaction(0, "up"))
        reactions.append(likedislike_page.toggle_reaction(1, "up"))
        reactions.append(likedislike_page.toggle_reaction(2, "down"))

        likedislike_page.open_liked_listings()
        likedislike_page.open_disliked_listings()
    finally:
        for reaction in reversed(reactions):
            likedislike_page.restore_reaction(reaction)
