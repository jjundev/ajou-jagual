from mpe_rerender import verified_references
from mpe_review_policy import POLICY_VERSION
"""Gate publication, then reuse course locks, backups and rollback."""
import json
from pathlib import Path
from mpe_contract import validate_fragment, validate_reviews, payload_hash
from mpe_render import PACK_DIR, artifact_hashes, check_artifacts, dump, names
from mpe_source import source_digest, sha256, inside
from mpe_shared import publish_files, ReviewPdfError
from mpe_types import ExplainError

def publish_explanation(pack, artifacts, fragments, reviews, destination, backup_dir, widgets=None):
    try:
        if source_digest(pack.path) != pack.sha256:
            raise ExplainError('입력 변경: 설명을 다시 검증하세요')
        destination = Path(destination).absolute()
        if destination != pack.path.parent.absolute():
            raise ExplainError('발행 위치는 입력 카드의 디렉터리여야 해요')
        errors = check_artifacts(pack, artifacts) + validate_reviews(pack, fragments, reviews, widgets)
        errors += [e for p in pack.problems for e in validate_fragment(p, fragments.get(p.id, ''))]
        if errors:
            raise ExplainError('발행 보류: ' + ' / '.join(errors))
        manifest = json.loads(artifacts.manifest.read_text(encoding='utf-8'))
        if manifest.get('version') != 2:
            raise ExplainError('발행 보류: 공용 자원 기준으로 다시 build 하세요')
        if manifest.get('review_policy_version') != POLICY_VERSION:
            raise ExplainError('발행 보류: manifest 검토 기준 불일치')
        if manifest['input_hash'] != payload_hash(pack, fragments, widgets):
            raise ExplainError('stage와 현재 조각 불일치')
        if not isinstance(reviews.get('artifact_hashes'), dict) or reviews['artifact_hashes'] != artifact_hashes(artifacts):
            raise ExplainError('검토 후 생성 파일 변경: 다시 화면·내용을 검토하세요')
        repo = Path(manifest['repo'])
        inside(pack.path, repo)
        references = reviews.get('references')
        if not isinstance(references, list):
            raise ExplainError('참조 자료 hash 목록 필요')
        for reference in references:
            path = inside(Path(reference['path']), repo)
            if not path.is_file() or sha256(path) != reference['sha256']:
                raise ExplainError('참조 자료 변경: ' + str(path))
        if not verified_references(references,repo,repo)[1]:
            raise ExplainError('발행 보류: 참조 그림을 포함한 모든 참조 hash 필요')
        stage_root = artifacts.html.parent.resolve()
        stem, fig_name, data_name = names(pack)
        allowed_roots = {fig_name, data_name}
        mapping = {}
        for src in artifacts.files:
            src = Path(src).absolute()
            inside(src, stage_root)
            relative = src.relative_to(stage_root)
            parts = relative.parts
            owned = (parts == (stem + '.html',) or parts == (PACK_DIR, stem + '.md')
                     or (len(parts) > 2 and parts[0] == PACK_DIR and parts[1] in allowed_roots))
            if not owned or relative.name == 'validation.json':
                raise ExplainError('소유하지 않은 산출 경로: ' + str(relative))
            dst = inside(destination / relative, repo)
            if dst.resolve() == pack.path.resolve():
                raise ExplainError('원본 덮어쓰기 금지')
            mapping[dst] = src
        # Report is deliberately outside the reviewed hash set (avoids self-hashing).
        report = stage_root / PACK_DIR / data_name / 'validation.json'
        dump(report, reviews)
        mapping[inside(destination / report.relative_to(stage_root), repo)] = report
        publish_files(mapping, Path(backup_dir))
        return tuple(mapping)
    except (OSError, ValueError, KeyError, TypeError, ReviewPdfError) as exc:
        if isinstance(exc, ExplainError):
            raise
        raise ExplainError(str(exc)) from exc
