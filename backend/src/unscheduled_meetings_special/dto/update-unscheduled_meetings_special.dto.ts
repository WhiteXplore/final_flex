import { PartialType } from '@nestjs/swagger';
import { CreateUnscheduledMeetingsSpecialDto } from './create-unscheduled_meetings_special.dto';

export class UpdateUnscheduledMeetingsSpecialDto extends PartialType(CreateUnscheduledMeetingsSpecialDto) {}
