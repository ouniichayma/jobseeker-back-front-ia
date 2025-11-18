from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .logic import match_resume_with_jobs
import tempfile, os
import os
from django.conf import settings

from .models import ResumeData, MatchedJob

class ResumeMatchingAPI(APIView):
    def post(self, request):
        resume_file = request.FILES.get("resume")
        if not resume_file:
            return Response({"error": "Aucun fichier PDF fourni"}, status=status.HTTP_400_BAD_REQUEST)

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            for chunk in resume_file.chunks():
                tmp.write(chunk)
            tmp_path = tmp.name

        try:
            csv_path = os.path.join(settings.BASE_DIR, "data", "offres_brutes", "all_jobs_combined.csv")
            results = match_resume_with_jobs(tmp_path, csv_path, top_n=10)

            # Extraire texte CV
            from .logic import extract_pdf_text
            resume_text = extract_pdf_text(tmp_path)

            # Supprimer fichier temporaire
            os.remove(tmp_path)

            # ✅ Sauvegarde en base
            resume_obj = ResumeData.objects.create(
                user=request.user if request.user.is_authenticated else None,
                file_name=resume_file.name,
                extracted_text=resume_text
            )

            matched_jobs = []
            for _, row in results.iterrows():
                job = MatchedJob.objects.create(
                    resume=resume_obj,
                    title=row["title"],
                    company=row.get("company", ""),
                    region=row.get("region", ""),
                    description=row.get("description", ""),
                    skills=row.get("skills", ""),
                    final_score=row["final_score"],
                    semantic_score=row["semantic_score"],
                    metadata_bonus=row["metadata_bonus"]
                )
                matched_jobs.append(job)

            # ✅ Retourner les résultats JSON
            return Response({
                "resume_id": resume_obj.id,
                "matched_jobs": results.to_dict(orient="records")
            })

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
