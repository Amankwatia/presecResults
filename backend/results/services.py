from decimal import Decimal, ROUND_HALF_UP


TWO_PLACES = Decimal("0.01")


class ResultCalculationService:
    @classmethod
    def calculate_grade(cls, final_total):
        final_total = Decimal(final_total)

        if final_total >= 80:
            return "A1"
        if final_total >= 70:
            return "B2"
        if final_total >= 60:
            return "B3"
        if final_total >= 50:
            return "C4"
        if final_total >= 45:
            return "C5"
        if final_total >= 40:
            return "C6"
        if final_total >= 35:
            return "D7"
        if final_total >= 30:
            return "E8"
        return "F9"

    @classmethod
    def round_score(cls, value):
        return Decimal(value).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)

    @classmethod
    def decimal_value(cls, value):
        return Decimal(str(value or 0))

    @classmethod
    def calculate_result_values(cls, result):
        component_scores = result.component_scores.select_related("assessment_component")
        raw_ca_total = sum(
            (cls.decimal_value(score.score) for score in component_scores),
            Decimal("0"),
        )
        raw_ca_maximum = sum(
            (
                cls.decimal_value(score.assessment_component.max_mark)
                for score in component_scores
            ),
            Decimal("0"),
        )

        ca_score = Decimal("0")
        if raw_ca_maximum > 0:
            ca_score = (
                raw_ca_total / raw_ca_maximum
            ) * cls.decimal_value(result.assessment_setup.ca_weight)

        raw_exam_score = cls.decimal_value(result.raw_exam_score)
        raw_exam_maximum = cls.decimal_value(
            result.raw_exam_maximum or result.assessment_setup.raw_exam_maximum
        )
        exam_score = Decimal("0")
        if raw_exam_maximum > 0:
            exam_score = (
                raw_exam_score / raw_exam_maximum
            ) * cls.decimal_value(result.assessment_setup.exam_weight)

        final_total = ca_score + exam_score

        return {
            "raw_ca_total": cls.round_score(raw_ca_total),
            "raw_ca_maximum": cls.round_score(raw_ca_maximum),
            "ca_score": cls.round_score(ca_score),
            "raw_exam_score": cls.round_score(raw_exam_score),
            "raw_exam_maximum": cls.round_score(raw_exam_maximum),
            "exam_score": cls.round_score(exam_score),
            "final_total": cls.round_score(final_total),
            "grade": cls.calculate_grade(final_total),
        }

    @classmethod
    def update_result(cls, result):
        values = cls.calculate_result_values(result)

        for field, value in values.items():
            setattr(result, field, value)

        result.save(update_fields=[*values.keys(), "updated_at"])
        return result
