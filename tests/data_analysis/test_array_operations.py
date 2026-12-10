from own_package.data_analysis import array_operations as ao


def test_dot_product():

    A = [0, 0, 1]
    B = [0, 1, 0]

    output = ao.dot_product(A, B)

    assert output[0] == 0
    assert output[1] == 0
