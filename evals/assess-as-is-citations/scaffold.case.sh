# Case setup: assess starts on an existing codebase with no Averforge state, so take .averforge/ out of the fixture.
git rm -rq .averforge
git -c user.name=eval -c user.email=eval@example.invalid commit -qm "Remove Averforge state"
