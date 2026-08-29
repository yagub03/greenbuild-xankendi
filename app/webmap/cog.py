from rio_cogeo.cogeo import cog_translate
from rio_cogeo.profiles import cog_profiles


def build_cog(src, dst):
    profile = cog_profiles.get("deflate"); profile.update({"BIGTIFF": "IF_SAFER"})
    cog_translate(str(src), str(dst), profile, in_memory=False, quiet=True)
    return str(dst)
