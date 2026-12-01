"""Before: internal layers for one fixed string-normalization operation."""


def create_mapper(transform):
    def run(values):
        output = []
        for value in values:
            output.append(transform(value))
        return output

    return {"run": run}


def _trim(value):
    return value.strip()


_mapper = create_mapper(_trim)


def normalize_names(names):
    return _mapper["run"](names)
